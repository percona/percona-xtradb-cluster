/* Copyright (C) 2013 Codership Oy <info@codership.com>

   This program is free software; you can redistribute it and/or modify
   it under the terms of the GNU General Public License as published by
   the Free Software Foundation; version 2 of the License.

   This program is distributed in the hope that it will be useful,
   but WITHOUT ANY WARRANTY; without even the implied warranty of
   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
   GNU General Public License for more details.

   You should have received a copy of the GNU General Public License along
   with this program; if not, write to the Free Software Foundation, Inc.,
   51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA. */

#ifndef WSREP_VAR_H
#define WSREP_VAR_H

#include <my_config.h>

#define WSREP_CLUSTER_NAME "my_wsrep_cluster"
#define WSREP_NODE_INCOMING_AUTO "AUTO"
#define WSREP_START_POSITION_ZERO "00000000-0000-0000-0000-000000000000:-1"
#define WSREP_CLUSTER_NAME_MAX_LEN 32

// MySQL variables funcs

#include <string>

#include "query_options.h"
#include "set_var.h"
class sys_var;
class set_var;
class THD;

int wsrep_init_vars();
int get_provider_option_value(const char *opts, const char *opt_name,
                              ulong *opt_value);

#define CHECK_ARGS (sys_var * self, THD * thd, set_var * var)
#define UPDATE_ARGS (sys_var * self, THD * thd, enum_var_type type)
#define DEFAULT_ARGS (THD * thd, enum_var_type var_type)
#define INIT_ARGS (const char *opt)

extern bool wsrep_on_check CHECK_ARGS;
extern bool wsrep_on_update UPDATE_ARGS;
extern bool wsrep_causal_reads_update UPDATE_ARGS;
extern bool wsrep_sync_wait_update UPDATE_ARGS;
extern bool wsrep_start_position_check CHECK_ARGS;
extern bool wsrep_start_position_update UPDATE_ARGS;
extern void wsrep_start_position_init INIT_ARGS;

extern bool wsrep_provider_check CHECK_ARGS;
extern bool wsrep_provider_update UPDATE_ARGS;
extern void wsrep_provider_init INIT_ARGS;

extern bool wsrep_provider_options_check CHECK_ARGS;
extern bool wsrep_provider_options_update UPDATE_ARGS;
extern void wsrep_provider_options_init INIT_ARGS;
/** Galera TLS settings, as reported by the provider. */
struct Wsrep_ssl_settings {
  bool enabled{false};  ///< socket.ssl
  std::string key;      ///< socket.ssl_key
  std::string ca;       ///< socket.ssl_ca
  std::string cert;     ///< socket.ssl_cert
};

/**
  Check whether the wsrep provider SSL context can be reloaded, that is
  whether a wsrep provider is loaded. Used to fail early, before any other
  TLS channel is reloaded.

  @param[out] error  error description on failure
  @retval false  reload possible
  @retval true   reload not possible
*/
extern bool wsrep_check_ssl_reload(std::string &error);

/**
  Reload wsrep provider SSL context, equivalent of
  SET GLOBAL wsrep_provider_options='socket.ssl_reload=1'.

  @param[out] error     error description on failure
  @param[out] settings  Galera TLS settings after the reload (on success)
  @retval false  success
  @retval true   failure
*/
extern bool wsrep_reload_ssl(std::string &error, Wsrep_ssl_settings &settings);

extern bool wsrep_cluster_address_check CHECK_ARGS;
extern bool wsrep_cluster_address_update UPDATE_ARGS;
extern void wsrep_cluster_address_init INIT_ARGS;

extern bool wsrep_cluster_name_check CHECK_ARGS;
extern bool wsrep_cluster_name_update UPDATE_ARGS;

extern bool wsrep_node_name_check CHECK_ARGS;
extern bool wsrep_node_name_update UPDATE_ARGS;

extern bool wsrep_node_address_check CHECK_ARGS;
extern bool wsrep_node_address_update UPDATE_ARGS;
extern void wsrep_node_address_init INIT_ARGS;

extern bool wsrep_sst_method_check CHECK_ARGS;
extern bool wsrep_sst_method_update UPDATE_ARGS;
extern void wsrep_sst_method_init INIT_ARGS;

extern bool wsrep_sst_receive_address_check CHECK_ARGS;
extern bool wsrep_sst_receive_address_update UPDATE_ARGS;

extern bool wsrep_sst_donor_check CHECK_ARGS;
extern bool wsrep_sst_donor_update UPDATE_ARGS;

extern bool wsrep_slave_threads_check CHECK_ARGS;
extern bool wsrep_slave_threads_update UPDATE_ARGS;

extern bool wsrep_desync_check CHECK_ARGS;
extern bool wsrep_desync_update UPDATE_ARGS;

extern bool wsrep_trx_fragment_size_check CHECK_ARGS;
extern bool wsrep_trx_fragment_size_update UPDATE_ARGS;

extern bool wsrep_trx_fragment_unit_update UPDATE_ARGS;

extern bool wsrep_max_ws_size_update UPDATE_ARGS;

extern bool wsrep_reject_queries_update UPDATE_ARGS;

extern bool wsrep_debug_update UPDATE_ARGS;

extern bool wsrep_replicate_myisam_check CHECK_ARGS;

extern bool pxc_strict_mode_check CHECK_ARGS;
extern bool pxc_strict_mode_update UPDATE_ARGS;

extern bool pxc_maint_mode_check CHECK_ARGS;
extern bool pxc_maint_mode_update UPDATE_ARGS;

#endif /* WSREP_VAR_H */
