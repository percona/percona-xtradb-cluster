/* Copyright 2008-2015 Codership Oy <http://www.codership.com>

   This program is free software; you can redistribute it and/or modify
   it under the terms of the GNU General Public License as published by
   the Free Software Foundation; version 2 of the License.

   This program is distributed in the hope that it will be useful,
   but WITHOUT ANY WARRANTY; without even the implied warranty of
   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
   GNU General Public License for more details.

   You should have received a copy of the GNU General Public License
   along with this program; if not, write to the Free Software
   Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307  USA */

#ifndef WSREP_MYSQLD_H
#define WSREP_MYSQLD_H

#include <mysql/plugin.h>

#include <vector>
#include "mysql/components/services/log_builtins.h"  // LogEvent
#include "mysqld.h"
#include "rpl_gtid.h"
#include "service_wsrep.h"
#include "sql/dd/types/tablespace.h"  // dd::fetch_tablespace_table_refs
#include "sql/system_variables.h"  // struct System_variables. Needed by WSREP_ON
#include "wsrep/provider.hpp"
#include "wsrep/streaming_context.hpp"
#include "wsrep_api.h"
#include "wsrep_server_state.h"

#define WSREP_UNDEFINED_TRX_ID ULLONG_MAX

#define WSREP_MYSQL_DB (const char *)"mysql"

class set_var;
class THD;
class Table_ref;

/* this while concept of consistency check was added so that pt-checksum
can run the command to consistency of the all the nodes of the cluster.
pt-checksum will fire DML with special version comment that will allow
execution of said DML in form of TOI. */
enum wsrep_consistency_check_mode {
  NO_CONSISTENCY_CHECK,
  CONSISTENCY_CHECK_DECLARED,
  CONSISTENCY_CHECK_RUNNING,
};

const char *wsrep_get_wsrep_status(wsrep_status status);

enum enum_wsrep_certification_rules {
  WSREP_CERTIFICATION_RULES_STRICT,
  WSREP_CERTIFICATION_RULES_OPTIMIZED
};

extern bool wsrep_replicate_set_stmt;

// MySQL wsrep options
extern const char *wsrep_provider;
extern const char *wsrep_provider_options;
extern const char *wsrep_cluster_name;
extern const char *wsrep_cluster_address;
extern const char *wsrep_node_name;
extern const char *wsrep_node_address;
extern const char *wsrep_node_incoming_address;
extern const char *wsrep_data_home_dir;
extern const char *wsrep_dbug_option;
extern long wsrep_slave_threads;
extern int wsrep_slave_count_change;
extern MYSQL_PLUGIN_IMPORT ulong wsrep_debug;
extern ulong wsrep_retry_autocommit;
extern bool wsrep_auto_increment_control;
extern bool wsrep_incremental_data_collection;
extern const char *wsrep_start_position;
extern ulong wsrep_max_ws_size;
extern ulong wsrep_max_ws_rows;
extern const char *wsrep_notify_cmd;
extern bool wsrep_certify_nonPK;
extern WsrepVersion wsrep_protocol_version;
extern ulong wsrep_forced_binlog_format;
extern bool wsrep_desync;
extern ulong wsrep_reject_queries;
extern bool wsrep_recovery;
extern bool wsrep_log_conflicts;
extern bool wsrep_load_data_splitting;
extern bool wsrep_restart_slave;
extern bool wsrep_restart_slave_activated;
extern bool wsrep_slave_FK_checks;
extern bool wsrep_slave_UK_checks;
extern ulong wsrep_trx_fragment_unit;
extern ulong wsrep_SR_store_type;
extern uint wsrep_ignore_apply_errors;
extern ulonglong wsrep_mode;
extern std::atomic<ulong> wsrep_running_threads;
extern ulong wsrep_certification_rules;
extern ulong wsrep_RSU_commit_timeout;
extern ulong wsrep_desync_pause_retry_timeout;
extern bool wsrep_allow_server_session;
extern uint wsrep_min_log_verbosity;

enum enum_wsrep_reject_types {
  WSREP_REJECT_NONE,    /* nothing rejected */
  WSREP_REJECT_ALL,     /* reject all queries, with UNKNOWN_COMMAND error */
  WSREP_REJECT_ALL_KILL /* kill existing connections and reject all queries*/
};

enum enum_wsrep_OSU_method {
  WSREP_OSU_TOI,
  WSREP_OSU_RSU,
  WSREP_OSU_NBO,
  WSREP_OSU_NONE,
};

enum enum_wsrep_sync_wait {
  WSREP_SYNC_WAIT_NONE = 0x0,
  // select, begin
  WSREP_SYNC_WAIT_BEFORE_READ = 0x1,
  WSREP_SYNC_WAIT_BEFORE_UPDATE_DELETE = 0x2,
  WSREP_SYNC_WAIT_BEFORE_INSERT_REPLACE = 0x4,
  WSREP_SYNC_WAIT_BEFORE_SHOW = 0x8,
  WSREP_SYNC_WAIT_MAX = 0xF
};

enum enum_wsrep_ignore_apply_error {
  WSREP_IGNORE_ERRORS_NONE = 0x0,
  WSREP_IGNORE_ERRORS_ON_RECONCILING_DDL = 0x1,
  WSREP_IGNORE_ERRORS_ON_RECONCILING_DML = 0x2,
  WSREP_IGNORE_ERRORS_ON_DDL = 0x4,
  WSREP_IGNORE_ERRORS_MAX = 0x7
};

// Streaming Replication
#define WSREP_FRAG_BYTES 0
#define WSREP_FRAG_ROWS 1
#define WSREP_FRAG_STATEMENTS 2

#define WSREP_SR_STORE_NONE 0
#define WSREP_SR_STORE_TABLE 1

extern const char *wsrep_fragment_units[];
extern const char *wsrep_SR_store_types[];
enum enum_wsrep_mode { WSREP_MODE_IGNORE_NATIVE_REPLICATION_FILTER_RULES = 0 };

enum enum_pxc_strict_modes {
  PXC_STRICT_MODE_DISABLED = 0,
  PXC_STRICT_MODE_PERMISSIVE,
  PXC_STRICT_MODE_ENFORCING,
  PXC_STRICT_MODE_MASTER
};
extern ulong pxc_strict_mode;

enum enum_pxc_maint_modes {
  PXC_MAINT_MODE_DISABLED = 0,
  PXC_MAINT_MODE_SHUTDOWN,
  PXC_MAINT_MODE_MAINTENANCE,
};
extern ulong pxc_maint_mode;
extern bool wsrep_pxc_maint_mode_forced;
extern ulong pxc_maint_transition_period;
extern bool pxc_encrypt_cluster_traffic;

enum enump_wsrep_encrypt_modes {
  WSREP_ENCRYPT_MODE_OFF = 0,
  WSREP_ENCRYPT_MODE_ON,
  WSREP_ENCRYPT_MODE_NONE,
};
extern ulong wsrep_gcache_encrypt;
extern ulong wsrep_disk_pages_encrypt;
extern bool wsrep_use_async_monitor;

extern bool pxc_force_flush_error_message;

// MySQL status variables
extern bool wsrep_new_cluster;
extern bool wsrep_connected;

extern bool wsrep_ready;
extern const char *wsrep_cluster_state_uuid;
extern long long wsrep_cluster_conf_id;
extern const char *wsrep_cluster_status;
extern long wsrep_cluster_size;
extern long wsrep_local_index;
extern long long wsrep_local_bf_aborts;
extern const char *wsrep_provider_name;
extern const char *wsrep_provider_version;
extern const char *wsrep_provider_vendor;
extern char *wsrep_provider_capabilities;
extern char *wsrep_cluster_capabilities;

int wsrep_show_status(THD *thd, SHOW_VAR *var, char *buff);
int wsrep_show_ready(THD *thd, SHOW_VAR *var, char *buff);
void wsrep_free_status(THD *thd);
void wsrep_update_cluster_state_uuid(const char *str);

/* Filters out --wsrep-new-cluster oprtion from argv[]
 * should be called in the very beginning of main() */
void wsrep_filter_new_cluster(int *argc, char *argv[]);

int wsrep_init();
bool wsrep_init_schema(THD *thd);
void wsrep_deinit();
void wsrep_recover();
bool wsrep_before_SE();  // initialize wsrep before storage
                         // engines (true) or after (false)
/* wsrep initialization sequence at startup
 * @param before wsrep_before_SE() value */
void wsrep_init_startup(bool before);

/* Recover streaming transactions from fragment storage */
void wsrep_recover_sr_from_storage(THD *);

/* Setup SST request methods that will be accepted by server */
bool wsrep_setup_allowed_sst_methods();

extern "C" wsrep_ws_handle_t *wsrep_thd_ws_handle(THD *thd);
extern "C" void wsrep_thd_set_trx_to_replay(THD *thd, uint64 trx_id);
extern "C" my_thread_id wsrep_thd_thread_id(THD *thd);
extern "C" wsrep_trx_id_t wsrep_thd_next_trx_id(THD *thd);
extern "C" wsrep_trx_id_t wsrep_thd_trx_id(THD *thd);
extern "C" void wsrep_thd_awake(THD *thd, bool signal);
extern "C" int wsrep_thd_retry_counter(THD *thd);
extern "C" void wsrep_handle_fatal_signal(int sig);
extern "C" void wsrep_thd_set_next_trx_id(THD *thd);
extern "C" void wsrep_set_thd_proc_info(THD *thd, const char *str);
extern "C" const char *wsrep_get_thd_proc_info(THD *thd);
extern "C" void wsrep_thd_auto_increment_variables(
    THD *, unsigned long long *offset, unsigned long long *increment);

extern "C" void wsrep_fire_rollbacker(THD *thd);
extern "C" uint32 wsrep_thd_wsrep_rand(THD *thd);
extern "C" time_t wsrep_thd_query_start(THD *thd);
extern void wsrep_close_client_connections(bool wait_to_end,
                                           bool server_shtudown);
extern "C" query_id_t wsrep_thd_wsrep_last_query_id(THD *thd);
extern "C" void wsrep_thd_set_wsrep_last_query_id(THD *thd, query_id_t id);

extern int wsrep_wait_committing_connections_close(int wait_time);
extern void wsrep_close_applier(THD *thd);
extern void wsrep_wait_appliers_close(THD *thd);
extern void wsrep_close_applier_threads(int count);

/* new defines */
extern void wsrep_stop_replication(THD *thd, bool is_server_shutdown);
extern bool wsrep_start_replication();
extern void wsrep_shutdown_replication();
extern bool wsrep_must_sync_wait(THD *thd,
                                 uint mask = WSREP_SYNC_WAIT_BEFORE_READ);
extern bool wsrep_sync_wait(THD *thd, uint mask = WSREP_SYNC_WAIT_BEFORE_READ);
extern bool wsrep_check_mode(uint mask);
extern enum wsrep::provider::status wsrep_sync_wait_upto_gtid(
    THD *thd, wsrep_gtid_t *upto, int timeout);
extern void wsrep_last_committed_id(wsrep_gtid_t *gtid);
extern int wsrep_check_opts(int argc, char *const *argv);
extern void wsrep_prepend_PATH(const char *path);
bool wsrep_append_parent_tables(THD *thd, Table_ref *table,
                                wsrep::key_array *keys);
bool wsrep_append_child_tables(THD *thd, Table_ref *tables,
                               wsrep::key_array *keys);

/* some inline functions are defined in wsrep_mysqld_inl.h */

/* Provide a wrapper of the WSREP_ON macro for plugins to use */
extern "C" bool wsrep_is_wsrep_on(void);

/* return non-const copy of thd->rewritten_query() */
extern String wsrep_thd_rewritten_query(THD *thd);

/* Other global variables */
extern wsrep_seqno_t wsrep_locked_seqno;

extern bool wsrep_provider_set;

#define WSREP_ON ((global_system_variables.wsrep_on) && wsrep_provider_set)

/* use xxxxxx_NNULL macros when thd pointer is guaranteed to be non-null to
 * avoid compiler warnings (GCC 6 and later) */
#define WSREP_NNULL(thd) (WSREP_ON && thd->variables.wsrep_on)

#define WSREP(thd) ((thd != NULL) && WSREP_NNULL(thd))

#define WSREP_CLIENT(thd) (WSREP(thd) && thd->wsrep_client_thread)

#define WSREP_EMULATE_BINLOG_NNULL(thd) \
  (WSREP_NNULL(thd) && wsrep_emulate_bin_log)

#define WSREP_EMULATE_BINLOG(thd) (WSREP(thd) && wsrep_emulate_bin_log)

#define WSREP_LOG(severity, fmt, ...)                              \
  do {                                                             \
    LogEvent()                                                     \
        .prio(severity)                                            \
        .subsys("WSREP")                                           \
        .component("WSREP")                                        \
        .source_line(__LINE__)                                     \
        .source_file(MY_BASENAME)                                  \
        .function(__FUNCTION__)                                    \
        .int_value("mlv", wsrep_min_log_verbosity)                 \
        .message(fmt, ##__VA_ARGS__);                              \
    if (pxc_force_flush_error_message) flush_error_log_messages(); \
  } while (0);

#define WSREP_DEBUG(fmt, ...) \
  if (wsrep_debug) WSREP_LOG(INFORMATION_LEVEL, fmt, ##__VA_ARGS__)
#define WSREP_INFO(fmt, ...) WSREP_LOG(INFORMATION_LEVEL, fmt, ##__VA_ARGS__)
#define WSREP_WARN(fmt, ...) WSREP_LOG(WARNING_LEVEL, fmt, ##__VA_ARGS__)
#define WSREP_SYSTEM(fmt, ...) WSREP_LOG(SYSTEM_LEVEL, fmt, ##__VA_ARGS__)

#define WSREP_ERROR(fmt, ...)                                         \
  do {                                                                \
    if (Wsrep_server_state::has_instance() &&                         \
        !Wsrep_server_state::instance().is_initialized_unprotected()) \
      pxc_force_flush_error_message = true;                           \
    WSREP_LOG(ERROR_LEVEL, fmt, ##__VA_ARGS__)                        \
  } while (0);

#define WSREP_FATAL(fmt, ...)                  \
  do {                                         \
    pxc_force_flush_error_message = true;      \
    WSREP_LOG(ERROR_LEVEL, fmt, ##__VA_ARGS__) \
  } while (0);

#define WSREP_LOG_CONFLICT_THD(thd, role)                                   \
  WSREP_LOG(INFORMATION_LEVEL,                                              \
            "%s: \n "                                                       \
            "  THD: %u, mode: %s, state: %s, conflict: %s, seqno: %lld\n "  \
            "  SQL: %s\n",                                                  \
            role, wsrep_thd_thread_id(thd), wsrep_thd_client_mode_str(thd), \
            wsrep_thd_client_state_str(thd),                                \
            wsrep_thd_transaction_state_str(thd),                           \
            (long long)wsrep_thd_trx_seqno(thd), wsrep_thd_query(thd));

#define WSREP_LOG_CONFLICT(bf_thd, victim_thd, bf_abort)                      \
  if (wsrep_debug || wsrep_log_conflicts) {                                   \
    WSREP_LOG(INFORMATION_LEVEL, "--------- CONFLICT DETECTED --------");     \
    WSREP_LOG(INFORMATION_LEVEL, "cluster conflict due to %s for threads:\n", \
              (bf_abort) ? "high priority abort" : "certification failure");  \
    if (bf_thd) WSREP_LOG_CONFLICT_THD(bf_thd, "Winning thread");             \
    if (victim_thd) WSREP_LOG_CONFLICT_THD(victim_thd, "Victim thread");      \
  }

#define WSREP_QUERY(thd)                                     \
  ((!opt_general_log_raw) && thd->rewritten_query().length() \
       ? wsrep_thd_rewritten_query(thd).c_ptr_safe()         \
       : thd->query().str)

// Use this for logging output received from the SST scripts
#define WSREP_SST_LOG(severity, s)                                 \
  do {                                                             \
    LogEvent()                                                     \
        .prio(severity)                                            \
        .subsys("WSREP-SST")                                       \
        .component("WSREP-SST")                                    \
        .source_line(__LINE__)                                     \
        .source_file(MY_BASENAME)                                  \
        .function(__FUNCTION__)                                    \
        .int_value("mlv", wsrep_min_log_verbosity)                 \
        .verbatim(s);                                              \
    if (pxc_force_flush_error_message) flush_error_log_messages(); \
  } while (0);

// Use this for output received from Galera (via the logging callback)
#define WSREP_GALERA_LOG(severity, s)                              \
  do {                                                             \
    LogEvent()                                                     \
        .prio(severity)                                            \
        .subsys("Galera")                                          \
        .component("Galera")                                       \
        .source_line(__LINE__)                                     \
        .source_file(MY_BASENAME)                                  \
        .function(__FUNCTION__)                                    \
        .int_value("mlv", wsrep_min_log_verbosity)                 \
        .verbatim(s);                                              \
    if (pxc_force_flush_error_message) flush_error_log_messages(); \
  } while (0);

extern bool wsrep_ready_get();
extern void wsrep_ready_wait();

class Ha_trx_info;
struct THD_TRANS;

extern mysql_mutex_t LOCK_wsrep_ready;
extern mysql_cond_t COND_wsrep_ready;
extern mysql_mutex_t LOCK_wsrep_sst;
extern mysql_cond_t COND_wsrep_sst;
extern mysql_mutex_t LOCK_wsrep_sst_init;
extern mysql_cond_t COND_wsrep_sst_init;
extern int wsrep_replaying;
extern mysql_mutex_t LOCK_wsrep_replaying;
extern mysql_cond_t COND_wsrep_replaying;
extern mysql_mutex_t LOCK_wsrep_slave_threads;
extern mysql_cond_t COND_wsrep_slave_threads;
extern mysql_mutex_t LOCK_wsrep_cluster_config;
extern mysql_mutex_t LOCK_wsrep_desync;
extern mysql_mutex_t LOCK_wsrep_SR_pool;
extern mysql_mutex_t LOCK_wsrep_SR_store;
extern mysql_mutex_t LOCK_wsrep_alter_tablespace;

extern bool wsrep_emulate_bin_log;
extern int wsrep_to_isolation;
extern rpl_sidno wsrep_sidno;

#ifdef HAVE_PSI_INTERFACE
extern PSI_cond_key key_COND_wsrep_thd;

extern PSI_mutex_key key_LOCK_wsrep_ready;
extern PSI_mutex_key key_COND_wsrep_ready;
extern PSI_mutex_key key_LOCK_wsrep_sst;
extern PSI_cond_key key_COND_wsrep_sst;
extern PSI_mutex_key key_LOCK_wsrep_sst_init;
extern PSI_cond_key key_COND_wsrep_sst_init;
extern PSI_mutex_key key_LOCK_wsrep_sst_thread;
extern PSI_cond_key key_COND_wsrep_sst_thread;
extern PSI_mutex_key key_LOCK_wsrep_replaying;
extern PSI_cond_key key_COND_wsrep_replaying;
extern PSI_mutex_key key_LOCK_wsrep_slave_threads;
extern PSI_cond_key key_COND_wsrep_slave_threads;
extern PSI_mutex_key key_LOCK_wsrep_cluster_config;
extern PSI_mutex_key key_LOCK_wsrep_desync;
extern PSI_mutex_key key_LOCK_wsrep_SR_pool;
extern PSI_mutex_key key_LOCK_wsrep_SR_store;

extern PSI_mutex_key key_LOCK_wsrep_alter_tablespace;

extern PSI_mutex_key key_LOCK_wsrep_global_seqno;
extern PSI_mutex_key key_LOCK_wsrep_thd_queue;
extern PSI_cond_key key_COND_wsrep_thd_queue;

extern PSI_mutex_key key_LOCK_wsrep_sst_thread;
extern PSI_cond_key key_COND_wsrep_sst_thread;

extern PSI_thread_key key_THREAD_wsrep_sst_joiner;
extern PSI_thread_key key_THREAD_wsrep_sst_donor;
extern PSI_thread_key key_THREAD_wsrep_sst_logger;
extern PSI_thread_key key_THREAD_wsrep_applier;
extern PSI_thread_key key_THREAD_wsrep_rollbacker;
extern PSI_thread_key key_THREAD_wsrep_post_rollbacker;

extern PSI_file_key key_file_wsrep_gra_log;
#endif /* HAVE_PSI_INTERFACE */

/*
  Wait until it is the turn of the replica worker's transaction to be ordered
  in Galera. Threads which are not replica workers go on immediately.

  @return false if the transaction must not be ordered in Galera, because one
          of the preceding transactions was given up. The error is set.
*/
[[nodiscard]] bool thd_enter_async_monitor(THD *thd);

/*
  To be called after every attempt to order the transaction in Galera, also
  when thd_enter_async_monitor() failed or did not wait.

  @param ordered  true if the write set got its place in Galera ordering.
                  Then the worker gives up its place in the async monitor, so
                  the transactions which follow may be ordered. Otherwise the
                  worker keeps its place: either the transaction is retried (or
                  replayed) and ordered then, or the worker gives up and
                  nothing that follows can be ordered.
*/
void thd_leave_async_monitor(THD *thd, bool ordered);

/*
  To be called by a replica worker whose transaction is not going to be
  ordered in Galera (e.g. its GTID has already been executed), so it does not
  block the transactions which follow in the async monitor. Other threads are
  ignored.
*/
void thd_skip_async_monitor(THD *thd);

/*
  To be called by a replica worker where it decides not to apply a statement:
  the statement is filtered out by the replication filters, or it failed and
  the error is ignored.

  A statement which is a transaction on its own (e.g. a DDL) is not going to
  be ordered in Galera, so the transaction is skipped in the async monitor.
  Call it after the GTID of the transaction is handled: if the transaction
  has a GTID and the binary log is enabled, an empty transaction is ordered
  in Galera for the GTID. The worker has left the monitor then, and there is
  nothing to skip.

  A statement of a multi-statement transaction is not the whole transaction,
  so nothing is done for it: the transaction is ordered when it commits, also
  when all its statements were filtered out (it is empty then).
*/
void thd_skip_async_monitor_for_ignored_statement(THD *thd);

/*
  To be called by a replica worker instead of
  thd_skip_async_monitor_for_ignored_statement(), where a statement is
  filtered out, but the GTID of the transaction is handled only later and
  the code which handles it cannot tell that the statement was filtered out
  (an account management statement is reported as executed successfully).

  The transaction is not skipped in the async monitor here. It is only
  marked, and Query_log_event::do_apply_event() skips it after the GTID is
  handled. If the transaction was skipped here, the empty transaction which
  is ordered in Galera for the GTID would not wait for its turn in the
  monitor.
*/
void thd_defer_skip_async_monitor_for_ignored_statement(THD *thd);

/*
  @return true if thd_defer_skip_async_monitor_for_ignored_statement() was
          called for the statement which the replica worker has just
          executed. The mark is cleared.
*/
[[nodiscard]] bool thd_take_deferred_skip_async_monitor_for_ignored_statement(
    THD *thd);

class Alter_info;
int wsrep_to_isolation_begin(THD *thd, const char *db_, const char *table_,
                             const Table_ref *table_list,
                             dd::Tablespace_table_ref_vec *trefs = NULL,
                             Alter_info *alter_info = NULL,
                             wsrep::key_array *fk_tables = NULL);
bool wsrep_thd_is_in_to_isolation(THD *thd, bool flock);
void wsrep_to_isolation_end(THD *thd);
void wsrep_NBO_end_phase_one(THD *thd);
int wsrep_NBO_begin_phase_two(THD *thd);

bool wsrep_append_SR_keys(THD *thd);
int wsrep_to_buf_helper(THD *thd, const char *query, uint query_len,
                        uchar **buf, size_t *buf_len);
int wsrep_create_sp(THD *thd, uchar **buf, size_t *buf_len);
int wsrep_create_trigger_query(THD *thd, uchar **buf, size_t *buf_len);
int wsrep_create_event_query(THD *thd, uchar **buf, size_t *buf_len);
int wsrep_alter_event_query(THD *thd, uchar **buf, size_t *buf_len);

bool wsrep_stmt_rollback_is_safe(THD *thd);

void wsrep_init_sidno(const wsrep_uuid_t &);
bool wsrep_node_is_donor();
bool wsrep_node_is_synced();
bool wsrep_replicate_GTID(THD *thd);
void free_gtid_event_buf(THD *thd);

void wsrep_init_SR();
void wsrep_verify_SE_checkpoint(const wsrep_uuid_t &uuid, wsrep_seqno_t seqno);
int wsrep_replay_from_SR_store(THD *, const wsrep_trx_meta_t &);
void wsrep_node_uuid(wsrep_uuid_t &);

class Log_event;
int wsrep_ignored_error_code(Log_event *ev, int error);
int wsrep_must_ignore_error(THD *thd);

typedef struct wsrep_key_arr {
  wsrep_key_t *keys;
  size_t keys_len;
} wsrep_key_arr_t;

bool wsrep_prepare_keys_for_isolation(THD *thd, const char *db,
                                      const char *table,
                                      const Table_ref *table_list,
                                      wsrep_key_arr_t *ka);
void wsrep_keys_free(wsrep_key_arr_t *key_arr);

typedef void (*wsrep_thd_processor_fun)(THD *, void *);
class Wsrep_thd_args {
 public:
  Wsrep_thd_args(wsrep_thd_processor_fun fun, void *args)
      : fun_(fun), args_(args) {}

  wsrep_thd_processor_fun fun() { return fun_; }

  void *args() { return args_; }

 private:
  Wsrep_thd_args(const Wsrep_thd_args &);
  Wsrep_thd_args &operator=(const Wsrep_thd_args &);

  wsrep_thd_processor_fun fun_;
  void *args_;
};

/**
 * Check if the wsrep provider (ie the Galera library) is capable of
 * doing streaming replication.
 * @return true if SR capable
 */
bool wsrep_provider_is_SR_capable();

/**
 * Initialize WSREP server instance.
 *
 * @return Zero on success, non-zero on error.
 */
int wsrep_init_server();

/**
 * Initialize WSREP globals. This should be done after server initialization
 * is complete and the server has joined to the cluster.
 *
 */
void wsrep_init_globals();

/**
 * Deinit and release WSREP resources.
 */
void wsrep_deinit_server();

/**
 * Convert streaming fragment unit (WSREP_FRAG_BYTES, WSREP_FRAG_ROWS...)
 * to corresponding wsrep-lib fragment_unit
 */
enum wsrep::streaming_context::fragment_unit wsrep_fragment_unit(ulong unit);

/* In 8.0, channels now have names
   Reserve the 'wsrep' name for the WSREP replication channels
*/
constexpr char WSREP_CHANNEL_NAME[] = "wsrep";
bool wsrep_is_wsrep_channel_name(const char *channel_name);

/* Simple RAII helper */
class wsrep_scope_guard {
 public:
  wsrep_scope_guard(std::function<void()> scope_enter,
                    std::function<void()> scope_leave)
      : _scope_leave(scope_leave) {
    scope_enter();
  }

  ~wsrep_scope_guard() { _scope_leave(); }

 private:
  std::function<void()> _scope_leave;
};


/**
 * Should the statement be replicated for the given table.
 */
bool wsrep_should_replicate_for_table(Table_ref * table_ref);

/**
 * User/Host components for the PXC internal session user.
 */
extern LEX_CSTRING PXC_INTERNAL_SESSION_USER;
extern LEX_CSTRING PXC_INTERNAL_SESSION_HOST;

bool wsrep_keyring_component_loaded();

/**
 * Rewrite the SET PASSWORD query into SET PASSWORD FOR before replication.
 */
bool wsrep_rewrite_set_password_query(THD *thd, const LEX_USER *lex_user,
                                      const char *new_password);

/**
 * Fix replicated query string.
 */
std::string wsrep_fix_received_query(const char *query, size_t query_len);

#endif /* WSREP_MYSQLD_H */
