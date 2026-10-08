#
# Run one scenario of a donor whose connection to the cluster ends while its
# SST donor thread is about to report, or is reporting, the end of the
# donation with sst_sent().
#
# node_1 is restarted and rejoins with IST from node_2, the donor. The donor
# thread of node_2 is held, the connection of node_2 to the cluster is ended,
# and the donor thread is released. On return both nodes are synced and the
# connection node_2 is usable.
#
# Parameters:
#
# $sst_sent_hold
#   inside  The donor thread is held inside the provider, in Galera's
#           sst_sent(). Ending the connection must wait for the call.
#   before  The donor thread is held just before it calls sst_sent(). The
#           end of the donation must not be passed to the provider.
#
# $sst_sent_action
#   disconnect  SET GLOBAL wsrep_cluster_address = ''.
#   shutdown    SHUTDOWN of node_2 (only with $sst_sent_hold = inside).
#   reconnect   Replication is stopped and started again before the donor
#               thread is released (only with $sst_sent_hold = before).
#

--echo #
--echo # Scenario: donor thread held $sst_sent_hold sst_sent(), $sst_sent_action
--echo #

--connection node_2
--let $node_2_cluster_address = `SELECT @@global.wsrep_cluster_address`
--let $node_2_log_error = $MYSQLTEST_VARDIR/log/mysqld.2.err

# The error log is checked through performance_schema.error_log, which also
# holds the entries of the scenarios and tests run before on this server
--let $sst_errors_before = `SELECT COUNT(*) FROM performance_schema.error_log WHERE DATA LIKE "%sst sent called when not SST donor%" OR DATA LIKE "%wsrep::sst_sent() returned an error%"`
--let $waits_before = `SELECT COUNT(*) FROM performance_schema.error_log WHERE DATA LIKE "%Waiting for sst_sent() to complete before disconnecting%"`
--let $skipped_before = `SELECT COUNT(*) FROM performance_schema.error_log WHERE DATA LIKE "%not reporting the end of the SST to the provider%"`

if ($sst_sent_hold == inside)
{
  --let $galera_sync_point = sst_sent
  --source include/galera_set_sync_point.inc
}
if ($sst_sent_hold == before)
{
  SET GLOBAL debug = '+d,syncpoint_wsrep_donor_before_sst_sent';
}

--echo # Restart node_1, it rejoins with IST from node_2
--connection node_1
--let $do_not_echo_parameters = 1
--let $restart_parameters = "restart: --wsrep_cluster_address=gcomm://127.0.0.1:$NODE_GALERAPORT_2"
--source include/restart_mysqld.inc
--source include/galera_wait_ready.inc

--connection node_2

if ($sst_sent_hold == inside)
{
  --source include/galera_wait_sync_point.inc
  --source include/galera_clear_sync_point.inc

  # Opened now: connections are not accepted once a shutdown has started,
  # and stopping replication closes the other client connections of node_2
  --connect node_2b, 127.0.0.1, root, , test, $NODE_MYPORT_2
  SET SESSION wsrep_sync_wait = 0;

  --connect node_2a, 127.0.0.1, root, , test, $NODE_MYPORT_2
  if ($sst_sent_action == shutdown)
  {
    --exec echo "wait" > $MYSQLTEST_VARDIR/tmp/mysqld.2.expect
    --send SHUTDOWN
  }
  if ($sst_sent_action == disconnect)
  {
    --send SET GLOBAL wsrep_cluster_address = ''
  }

  --echo # Ending the connection must wait for sst_sent()
  --connection node_2b
  --let $wait_condition = SELECT COUNT(*) > $waits_before FROM performance_schema.error_log WHERE DATA LIKE "%Waiting for sst_sent() to complete before disconnecting%"
  --source include/wait_condition.inc

  # The server is disconnecting (wsrep_cluster_status is non-Primary), Galera
  # itself is still the donor
  --let $local_state = query_get_value(SHOW STATUS LIKE 'wsrep_local_state_comment', Value, 1)
  --let $assert_text = Galera on node_2 must still be the donor
  --let $assert_cond = "$local_state" = "Donor/Desynced"
  --source include/assert.inc

  --echo # Let the donor thread continue
  # Releasing the donor thread lets the server close this connection, possibly
  # before the reply is read
  --disable_query_log
  --error 0,CR_SERVER_LOST,CR_SERVER_GONE_ERROR
  --eval SET GLOBAL wsrep_provider_options = 'signal=$galera_sync_point'
  --enable_query_log
  if ($sst_sent_action == shutdown)
  {
    --source include/wait_until_disconnected.inc
  }
  --disconnect node_2b

  --connection node_2a
  --error 0,CR_SERVER_LOST,CR_SERVER_GONE_ERROR
  --reap
  --disconnect node_2a

  if ($sst_sent_action == shutdown)
  {
    # performance_schema.error_log does not survive the restart of node_2,
    # the log written while it was shutting down is checked in the file
    --connection node_1
    --let $assert_text = node_2 must not report sst_sent() to a closed provider
    --let $assert_file = $node_2_log_error
    --let $assert_select = sst sent called when not SST donor
    --let $assert_count = 0
    --source include/assert_grep.inc

    --let $assert_text = sst_sent() on node_2 must not fail
    --let $assert_file = $node_2_log_error
    --let $assert_select = wsrep::sst_sent\(\) returned an error
    --let $assert_count = 0
    --source include/assert_grep.inc

    --echo # Restart node_2
    --connection node_2
    --let $_expect_file_name = $MYSQLTEST_VARDIR/tmp/mysqld.2.expect
    --let $restart_parameters = restart
    --source include/start_mysqld.inc
    --source include/galera_wait_ready.inc

    # The donor thread drops the SST user after sst_sent(), but the shutdown
    # may have closed its session first (it is not dropped on startup).
    # Remove a leftover locally so that the next scenario starts from the
    # same state.
    --disable_query_log
    --disable_warnings
    SET SESSION wsrep_on = OFF;
    SET SESSION sql_log_bin = OFF;
    DROP USER IF EXISTS 'mysql.pxc.sst.user'@localhost;
    SET SESSION sql_log_bin = ON;
    SET SESSION wsrep_on = ON;
    --enable_warnings
    --enable_query_log
  }

  if ($sst_sent_action == disconnect)
  {
    # Stopping replication has closed the connection node_2, open it again
    --disconnect node_2
    --connect node_2, 127.0.0.1, root, , test, $NODE_MYPORT_2

    # The donor thread drops the SST user after sst_sent(). Let it finish
    # before reconnecting: restarting replication closes the local sessions,
    # including the one dropping the user.
    SET SESSION wsrep_on = OFF;
    --let $wait_condition = SELECT COUNT(*) = 0 FROM mysql.user WHERE user = 'mysql.pxc.sst.user'
    --source include/wait_condition.inc
    SET SESSION wsrep_on = ON;

    --echo # Reconnect node_2 to the cluster
    --disable_query_log
    --eval SET GLOBAL wsrep_cluster_address = '$node_2_cluster_address'
    --enable_query_log
    --source include/galera_wait_ready.inc
  }
}

if ($sst_sent_hold == before)
{
  SET DEBUG_SYNC = 'now WAIT_FOR reached_wsrep_donor_before_sst_sent';
  SET GLOBAL debug = '-d,syncpoint_wsrep_donor_before_sst_sent';

  --echo # Stop replication on node_2 while the donor thread is held
  # Other client connections on node_2 are closed by this
  SET GLOBAL wsrep_cluster_address = '';

  if ($sst_sent_action == disconnect)
  {
    --echo # Let the donor thread report the end of the SST
    SET DEBUG_SYNC = 'now SIGNAL continue_wsrep_donor_before_sst_sent';

    --echo # The end of the SST is not passed to the closed provider
    # The node is disconnected: no sync wait
    SET SESSION wsrep_sync_wait = 0;
    --let $wait_condition = SELECT COUNT(*) > $skipped_before FROM performance_schema.error_log WHERE DATA LIKE "%not reporting the end of the SST to the provider%"
    --source include/wait_condition.inc
    SET SESSION wsrep_sync_wait = DEFAULT;

    # The donor thread drops the SST user after sst_sent(). Let it finish
    # before reconnecting: restarting replication closes the local sessions,
    # including the one dropping the user.
    SET SESSION wsrep_on = OFF;
    --let $wait_condition = SELECT COUNT(*) = 0 FROM mysql.user WHERE user = 'mysql.pxc.sst.user'
    --source include/wait_condition.inc
    SET SESSION wsrep_on = ON;
  }

  --echo # Reconnect node_2 to the cluster
  --disable_query_log
  --eval SET GLOBAL wsrep_cluster_address = '$node_2_cluster_address'
  --enable_query_log
  --source include/galera_wait_ready.inc

  if ($sst_sent_action == reconnect)
  {
    --echo # Let the donor thread report the end of the SST
    SET DEBUG_SYNC = 'now SIGNAL continue_wsrep_donor_before_sst_sent';

    --echo # The end of the SST is not passed to the new connection
    --let $wait_condition = SELECT COUNT(*) > $skipped_before FROM performance_schema.error_log WHERE DATA LIKE "%not reporting the end of the SST to the provider%"
    --source include/wait_condition.inc

    # The donor thread drops the SST user after sst_sent(), let it finish so
    # that the next scenario starts from the same state
    SET SESSION wsrep_on = OFF;
    --let $wait_condition = SELECT COUNT(*) = 0 FROM mysql.user WHERE user = 'mysql.pxc.sst.user'
    --source include/wait_condition.inc
    SET SESSION wsrep_on = ON;
  }

  SET DEBUG_SYNC = 'RESET';
}

--let $wait_condition = SELECT VARIABLE_VALUE = 2 FROM performance_schema.global_status WHERE VARIABLE_NAME = 'wsrep_cluster_size'
--source include/wait_condition.inc
--let $wait_condition = SELECT VARIABLE_VALUE = 'Synced' FROM performance_schema.global_status WHERE VARIABLE_NAME = 'wsrep_local_state_comment'
--source include/wait_condition.inc

if ($sst_sent_action != shutdown)
{
  --let $assert_text = node_2 must not report sst_sent() to a closed provider or to another connection
  --let $assert_cond = [SELECT COUNT(*) FROM performance_schema.error_log WHERE DATA LIKE "%sst sent called when not SST donor%" OR DATA LIKE "%wsrep::sst_sent() returned an error%"] = $sst_errors_before
  --source include/assert.inc
}

--connection node_1
--let $wait_condition = SELECT VARIABLE_VALUE = 'Synced' FROM performance_schema.global_status WHERE VARIABLE_NAME = 'wsrep_local_state_comment'
--source include/wait_condition.inc
