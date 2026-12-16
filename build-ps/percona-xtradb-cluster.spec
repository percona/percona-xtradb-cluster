# Copyright (c) 2000, 2010, Oracle and/or its affiliates. All rights reserved.
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; version 2 of the License.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; see the file COPYING. If not, write to the
# Free Software Foundation, Inc., 51 Franklin St, Fifth Floor, Boston
# MA  02110-1301  USA.

##############################################################################
# Some common macro definitions
##############################################################################

%define _build_id_links none
%undefine _missing_build_ids_terminate_build

%define galera_src_dir percona-xtradb-cluster-galera
%define galera_docs /usr/share/doc/%{galera_src_dir}

%define galera_src_dir2 percona-xtradb-cluster-garbd-3
%define galera_docs2 /usr/share/doc/%{galera_src_dir2}

Prefix: %{_prefix}
Prefix: %{_sysconfdir}
# NOTE: "vendor" is used in upgrade/downgrade check, so you can't
# change these, has to be exactly as is.
%define mysql_old_vendor        MySQL AB
%define mysql_vendor_2          Sun Microsystems, Inc.
%define mysql_vendor            Oracle and/or its affiliates
%define percona_server_vendor   Percona, Inc

%define mysql_version @@MYSQL_VERSION@@
%define redhatversion %(lsb_release -rs | awk -F. '{ print $1}')
%define percona_server_version @@PERCONA_VERSION@@
%define rpm_release @@RPM_RELEASE@@
%define revision @@REVISION@@
%if 0%{?amzn} == 2023
  %define distribution  amzn2023
  %define rhel 9
%else
  %define distribution  rhel%{redhatversion}
%endif
# By default a build will be done in normal mode
%{?enable_fipsmode: %global enable_fipsmode 1}

%if 0%{?rhel} >= 8 || 0%{?amzn} == 2023
%global pxc_telemetry          /usr/local/percona/telemetry/pxc
%endif

%if 0%{?rhel} >= 8 || 0%{?amzn} == 2023
%global add_fido_plugins 1
%else
%global add_fido_plugins 0
%endif # rhel8 or above

#
%bcond_with tokudb
#
%if %{with tokudb}
  %define TOKUDB_FLAGS -DWITH_VALGRIND=OFF -DUSE_VALGRIND=OFF -DDEBUG_EXTNAME=OFF -DBUILD_TESTING=OFF -DUSE_GTAGS=OFF -DUSE_CTAGS=OFF -DUSE_ETAGS=OFF -DUSE_CSCOPE=OFF -DTOKUDB_BACKUP_PLUGIN_VERSION=%{tokudb_backup_version}
  %define TOKUDB_DEBUG_ON -DTOKU_DEBUG_PARANOID=ON
  %define TOKUDB_DEBUG_OFF -DTOKU_DEBUG_PARANOID=OFF
%else
  %define TOKUDB_FLAGS %{nil}
  %define TOKUDB_DEBUG_ON %{nil}
  %define TOKUDB_DEBUG_OFF %{nil}
%endif
#

# Pass path to mecab lib
%{?with_mecab: %global mecab_option -DWITH_MECAB=%{with_mecab}}
%{?with_mecab: %global mecab 1}

# Profile-Guided Optimization: enabled by default
# To disable: pass --define 'without_pgo 1' to rpmbuild
%{!?without_pgo: %global pgo 1}

# EL8's dwz (rpm-build debug-info compressor) crashes on the debug info
# produced by PGO+LTO builds:
#     dwz: dwz.c:8584: adjust_exprloc: Assertion `refd != NULL &&
#          !refd->die_remove' failed.
#     Aborted (core dumped)
# Two side effects: (a) find-debuginfo fails, (b) the aborted dwz process
# writes /usr/lib/debug/core.NNN into the buildroot, which then trips
# check-buildroot when it discovers the buildroot path embedded in the
# core file. Newer distros (EL9+) have a fixed dwz, so gate this narrowly.
# Turning off dwz_opts skips the compression pass entirely - debuginfo
# packages are slightly larger but functionally identical.
%if 0%{?rhel} == 8
%global _find_debuginfo_dwz_opts %{nil}
%endif

 %define boost_req boost-devel
 %define gcc_req gcc-c++

%if 0%{?rocksdb}
  %global ROCKSDB_FLAGS -DWITH_ROCKSDB=1
%else
  %global ROCKSDB_FLAGS -DWITH_ROCKSDB=0
%endif

%if %{undefined scons_args}
 %define scons_args %{nil}
%endif

#Placeholder should be replaced on preparation stage
%if %{undefined galera_version}
 %define galera_version 4.21
%endif

%if %{undefined galera_revision}
 %define galera_revision %{revision}
%endif

%if %{undefined pxcg_revision}
 %define pxcg_revision %{revno}
%endif

%ifarch i686
 %define scons_arch arch=i686
%else
 %define scons_arch %{nil}
%endif

%define mysqld_user     mysql
%define mysqld_group    mysql
%define mysqldatadir    /var/lib/mysql
#
%{!?wsrep_version:%global wsrep_version @@WSREP_VERSION@@}
#
%if %{undefined rpm_version}
%define rpm_version     1
%endif

%if %{undefined rel}
%define rel     1
%endif

%define release_tag     %{nil}
%if %{undefined dist}
    %define release         %{release_tag}%{rpm_version}.%{distribution}
%else
    %define release         %{release_tag}%{rpm_version}.%{dist}
%endif

#
%bcond_with systemd
#
%if %{with systemd}
  %define systemd 1
%else
  %if 0%{?rhel} > 6 || 0%{?amzn} == 2023
    %define systemd 1
  %else
    %define systemd 0
  %endif
%endif

#
# Macros we use which are not available in all supported versions of RPM
#
# - defined/undefined are missing on RHEL4
#
%if %{expand:%{?defined:0}%{!?defined:1}}
%define defined()       %{expand:%%{?%{1}:1}%%{!?%{1}:0}}
%endif
%if %{expand:%{?undefined:0}%{!?undefined:1}}
%define undefined()     %{expand:%%{?%{1}:0}%%{!?%{1}:1}}
%endif

%undefine __perl_provides
%undefine __perl_requires

%define commercial 0

# ----------------------------------------------------------------------------
# Source name
# ----------------------------------------------------------------------------
%if %{undefined src_base}
  %define src_base Percona-XtraDB-Cluster
%endif
%define src_dir %{src_base}-%{mysql_version}

%if %{undefined feature_set}
  %define feature_set community
%endif

%if %{undefined compilation_comment_debug}
%if 0%{?enable_fipsmode}
    %define compilation_comment_debug       Percona XtraDB Cluster Pro - Debug (GPL), Release rel%{percona_server_version}, Revision %{revision}, WSREP version %{wsrep_version}
%else
    %define compilation_comment_debug       Percona XtraDB Cluster - Debug (GPL), Release rel%{percona_server_version}, Revision %{revision}, WSREP version %{wsrep_version}
%endif
%endif
%if %{undefined compilation_comment_release}
%if 0%{?enable_fipsmode}
    %define compilation_comment_release     Percona XtraDB Cluster Pro (GPL), Release rel%{percona_server_version}, Revision %{revision}, WSREP version %{wsrep_version}
%else
    %define compilation_comment_release     Percona XtraDB Cluster (GPL), Release rel%{percona_server_version}, Revision %{revision}, WSREP version %{wsrep_version}
%endif
%endif

#%%define server_suffix -80

%if 0%{?rhel} > 6 || 0%{?amzn} == 2023
    %define distro_req           chkconfig nmap nc
%else
    %define distro_req           chkconfig nc
%endif


%if %{undefined distro_specific}
%define distro_specific 0
%endif
%if %{distro_specific}
  %if %(test -f /etc/enterprise-release && echo 1 || echo 0)
    %define oelver %(rpm -qf --qf '%%{version}\\n' /etc/enterprise-release | sed -e 's/^\\([0-9]*\\).*/\\1/g')
    %if "%oelver" == "4"
      %define distro_description        Oracle Enterprise Linux 4
      %define distro_releasetag         oel4
      %define distro_buildreq           gcc-c++ gperf ncurses-devel perl readline-devel time zlib-devel libaio-devel bison cmake
      %define distro_requires           chkconfig coreutils grep procps shadow-utils %distro_req
    %else
      %if "%oelver" == "5"
        %define distro_description      Oracle Enterprise Linux 5
        %define distro_releasetag       oel5
        %define distro_buildreq         gcc-c++ gperf ncurses-devel perl readline-devel time zlib-devel libaio-devel bison cmake
        %define distro_requires         chkconfig coreutils grep procps shadow-utils %distro_req
      %else
        %{error:Oracle Enterprise Linux %{oelver} is unsupported}
      %endif
    %endif
  %else
    %if %(test -f /etc/redhat-release && echo 1 || echo 0)
      %define rhelver %(rpm -qf --qf '%%{version}\\n' /etc/redhat-release | sed -e 's/^\\([0-9]*\\).*/\\1/g')
      %if 0%{?rhel} < 5
        %define distro_description      Red Hat Enterprise Linux 4
        %define distro_releasetag       rhel4
        %define distro_buildreq         gcc-c++ gperf ncurses-devel perl readline-devel time zlib-devel libaio-devel bison cmake
        %define distro_requires         chkconfig coreutils grep procps shadow-utils %distro_req
      %else
        %if 0%{?rhel} < 6
          %define distro_description    Red Hat Enterprise Linux 5
          %define distro_releasetag     rhel5
          %define distro_buildreq       gcc-c++ gperf ncurses-devel perl readline-devel time zlib-devel libaio-devel bison cmake
          %define distro_requires       chkconfig coreutils grep procps shadow-utils %distro_req
        %else
          %if 0%{?rhel} < 7
            %define distro_description    Red Hat Enterprise Linux 6
            %define distro_releasetag     rhel6
            %define distro_buildreq       gcc-c++ gperf ncurses-devel perl readline-devel time zlib-devel libaio-devel bison cmake
            %define distro_requires       chkconfig coreutils grep procps shadow-utils %distro_req
          else
            %if 0%{?rhel} < 8
              %define distro_description    Red Hat Enterprise Linux 7
              %define distro_releasetag     rhel7
              %define distro_buildreq       gcc-c++ gperf ncurses-devel perl readline-devel time zlib-devel libaio-devel bison cmake
              %define distro_requires       chkconfig coreutils grep procps shadow-utils %distro_req
            else
             %if 0%{?rhel} < 9
               %define distro_description    Red Hat Enterprise Linux 8
               %define distro_releasetag     rhel8
               %define distro_buildreq       gcc-c++ gperf ncurses-devel perl readline-devel time zlib-devel libaio-devel bison cmake
               %define distro_requires       chkconfig coreutils grep procps shadow-utils %distro_req
             else
               %define distro_description    Red Hat Enterprise Linux 9
               %define distro_releasetag     rhel9
               %define distro_buildreq       gcc-c++ gperf ncurses-devel perl readline-devel time zlib-devel libaio-devel bison cmake
               %define distro_requires       chkconfig coreutils grep procps shadow-utils %distro_req
             %endif
            %endif
          %endif    
        %endif
      %endif
    %else
      %if %(test -f /etc/amazon-linux-release && echo 1 || echo 0)
        %define distro_description    Amazon Linux 2023
        %define distro_releasetag     amzn2023
        %define distro_buildreq       gcc-c++ gperf ncurses-devel perl readline-devel time zlib-devel libaio-devel bison cmake
        %define distro_requires       chkconfig coreutils grep procps shadow-utils %distro_req
      %endif
      %if %(test -f /etc/SuSE-release && echo 1 || echo 0)
        %define susever %(rpm -qf --qf '%%{version}\\n' /etc/SuSE-release)
        %if "%susever" == "10"
          %define distro_description    SUSE Linux Enterprise Server 10
          %define distro_releasetag     sles10
          %define distro_buildreq       gcc-c++ gdbm-devel gperf ncurses-devel openldap2-client readline-devel zlib-devel libaio-devel bison cmake
          %define distro_requires       aaa_base coreutils grep procps pwdutils
        %else
          %if "%susever" == "11"
            %define distro_description  SUSE Linux Enterprise Server 11
            %define distro_releasetag   sles11
            %define distro_buildreq     gcc-c++ gdbm-devel gperf ncurses-devel openldap2-client procps pwdutils readline-devel zlib-devel libaio-devel bison cmake
            %define distro_requires     aaa_base coreutils grep procps pwdutils
          %else
            %{error:SuSE %{susever} is unsupported}
          %endif
        %endif
      %else
        %{error:Unsupported distribution}
      %endif
    %endif
  %endif
%else
  %define generic_kernel %(uname -r | cut -d. -f1-2)
  %define distro_description            Generic Linux (kernel %{generic_kernel})
  %define distro_releasetag             linux%{generic_kernel}
  %define distro_buildreq               gcc-c++ gperf ncurses-devel perl readline-devel time zlib-devel libaio-devel bison cmake
  %define distro_requires               coreutils grep procps /sbin/chkconfig /usr/sbin/useradd /usr/sbin/groupadd
%endif

# ----------------------------------------------------------------------------
# Support optional "tcmalloc" library (experimental)
# ----------------------------------------------------------------------------
%if %{defined malloc_lib_target}
%define WITH_TCMALLOC 1
%else
%define WITH_TCMALLOC 0
%endif

# Version for compat libs
%if 0%{?rhel} == 7 || 0%{?rhel} == 8
%global compatver             5.6.28
%global percona_compatver     25.14
%global compatlib             18
%global compatsrc             https://downloads.percona.com/downloads/Percona-XtraDB-Cluster-56/Percona-XtraDB-Cluster-%{compatver}-%{percona_compatver}/binary/redhat/6/x86_64/Percona-XtraDB-Cluster-shared-56-%{compatver}-%{percona_compatver}.1.el6.x86_64.rpm
%endif


##############################################################################
# Configuration based upon above user input, not to be set directly
##############################################################################

%if %{commercial}
%define license_files_server    LICENSE.mysql
%define license_type            Commercial
%else
%define license_files_server    README.md
%define license_type            GPL
%endif

##############################################################################
# Main spec file section
##############################################################################

Name:           percona-xtradb-cluster
Summary:        A High Availability solution based on Percona Server and Galera
Group:          Applications/Databases
Version:        %{mysql_version}
Release:        %{release}

Distribution:   %{distro_description}
License:        Copyright (c) 2000, 2010, %{mysql_vendor}.  All rights reserved.  Use is subject to license terms. Under the GNU General Public License (http://www.gnu.org/licenses/).
Source:         http://downloads.percona.com/redir/downloads/Percona-XtraDB-Cluster/LATEST/source/%{src_dir}.tar.gz
Source999:      call-home.sh
URL:            http://www.percona.com/
Packager:       Percona MySQL Development Team <mysqldev@percona.com>
Vendor:         %{percona_server_vendor}
Requires:       %{distro_requires}
Requires:             percona-xtradb-cluster-server = %{version}-%{release}
Requires:             percona-xtradb-cluster-client = %{version}-%{release}
Provides:       mysql-server galera-57 galera-57-debuginfo
BuildRequires:  %{distro_buildreq} pam-devel openssl-devel numactl-devel
%if 0%{?amzn} == 2023
BuildRequires:  check-devel glibc-devel %{gcc_req} openssl-devel %{boost_req} check-devel openldap-devel
%else
BuildRequires:  scons check-devel glibc-devel %{gcc_req} openssl-devel %{boost_req} check-devel openldap-devel
%endif
%if 0%{?systemd}
BuildRequires:  systemd
%endif
Conflicts: Percona-XtraDB-Cluster-galera-2 Percona-XtraDB-Cluster-galera-3
Obsoletes: galera-57

# Think about what you use here since the first step is to
# run a rm -rf
BuildRoot:    %{_tmppath}/%{name}-%{version}-build

# From the manual
%description
Percona XtraDB Cluster is based on the Percona Server database server and
provides a High Availability solution.
Percona XtraDB Cluster provides synchronous replication, supports
multi-master replication, parallel applying on slaves, automatic node
provisioning with primary focus on data consistency.

Percona recommends that all production deployments be protected with a support
contract (http://www.percona.com/mysql-support/) to ensure the highest uptime,
be eligible for hot fixes, and boost your team's productivity.

This is a meta-package which installs server, client and galera-3.

##############################################################################
# Sub package definition
##############################################################################
%package -n percona-xtradb-cluster-full
Summary:        Percona XtraDB Cluster - full package
Group:          Applications/Databases
Requires:       %{distro_requires}
Requires:       percona-xtradb-cluster-server = %{version}-%{release}
Requires:       percona-xtradb-cluster-client = %{version}-%{release}
Requires:       percona-xtradb-cluster-devel = %{version}-%{release}
Requires:       percona-xtradb-cluster-test = %{version}-%{release}
%if 0%{?rhel} == 8
Requires:       percona-xtradb-cluster-server-debuginfo = %{version}-%{release}
Requires:       percona-xtradb-cluster-client-debuginfo = %{version}-%{release}
Requires:       percona-xtradb-cluster-test-debuginfo = %{version}-%{release}
Requires:       percona-xtradb-cluster-shared-debuginfo = %{version}-%{release}
Requires:       percona-xtradb-cluster-garbd-debuginfo = %{version}-%{release}
Requires:       percona-xtradb-cluster-mysql-router-debuginfo = %{version}-%{release}
%else
Requires:       percona-xtradb-cluster-debuginfo = %{version}-%{release}
%endif
Requires:       percona-xtradb-cluster-garbd = %{version}-%{release}
Conflicts:      percona-xtradb-cluster-pro-full

%description -n percona-xtradb-cluster-full
This is a meta-package which provides the full suite of Percona XtraDB
Cluster 56 packages including the debuginfo. Recommended.
# ----------------------------------------------------------------------------

%package -n percona-xtradb-cluster-server
Summary:        Percona XtraDB Cluster - server package
Group:          Applications/Databases
Requires:       %{distro_requires}
Requires:             percona-xtradb-cluster-client = %{version}-%{release}
Requires:             percona-xtradb-cluster-shared = %{version}-%{release}
Requires:             percona-xtradb-cluster-icu-data-files = %{version}-%{release}
Requires:             selinux-policy
Requires:             policycoreutils
Requires:             curl, nmap, nc
%if 0%{?rhel} >= 8 || 0%{?amzn} == 2023
Requires:	      percona-telemetry-agent
# pyclustercheck runs under python3 and imports the MySQLdb module,
# which rpm's shebang-based dependency generator cannot detect
Recommends:           python3-mysqlclient
%endif
Requires(pre):        policycoreutils
Requires(post):       policycoreutils
Requires(postun):     policycoreutils
%if 0%{?rhel} == 8 || 0%{?rhel} == 9 || 0%{?amzn} == 2023 || 0%{?rhel} == 10
Requires:             policycoreutils-python-utils
Requires(pre):        policycoreutils-python-utils
Requires(post):       policycoreutils-python-utils
Requires(postun):     policycoreutils-python-utils
%else
Requires:             policycoreutils-python
Requires(pre):        policycoreutils-python
Requires(post):       policycoreutils-python
Requires(postun):     policycoreutils-python
%endif
%if 0%{?rhel} == 6
BuildRequires: 		selinux-policy
%else
BuildRequires: 		selinux-policy-devel
%endif
%ifarch x86_64
%if 0%{?compatlib}
%if 0%{?rhel} == 7
Requires:             percona-xtradb-cluster-shared-compat = %{version}-%{release}
%endif
%endif
%endif
Requires:             socat iproute perl-DBI perl-DBD-MySQL
Requires:             perl(Data::Dumper) which qpress
%if 0%{?systemd}
Requires(post):   systemd
Requires(preun):  systemd
Requires(postun): systemd
%else
Requires(post):   /sbin/chkconfig
Requires(preun):  /sbin/chkconfig
Requires(preun):  /sbin/service
%endif
Obsoletes:      community-mysql-bench
Obsoletes:      mysql-bench
Obsoletes:      mariadb-connector-c-config mariadb11.8-connector-c-config
Obsoletes:      mariadb-backup mariadb11.8-backup
Obsoletes:      mariadb-bench mariadb11.8-bench
Obsoletes:      mariadb-server mariadb11.8-server
Obsoletes:      mariadb-server-galera mariadb11.8-server-galera
Obsoletes:      mariadb-server-utils mariadb11.8-server-utils
Obsoletes:      mariadb-galera-server mariadb11.8-galera-server
Obsoletes:      mariadb-gssapi-server mariadb11.8-gssapi-server
Obsoletes:      mariadb-oqgraph-engine mariadb11.8-oqgraph-engine
Obsoletes:      mysql8.4-server < 99
Obsoletes:      mysql8.4 < 99
Obsoletes:      mysql8.4-common < 99
Obsoletes:      mysql8.4-errmsg < 99
Provides:       mysql-server MySQL-server
Conflicts:      Percona-SQL-server-50 Percona-Server-server-51 Percona-Server-server-55 Percona-Server-server-56 Percona-Server-server-57
Conflicts:      percona-xtradb-cluster-server-pro

%description -n percona-xtradb-cluster-server
Percona XtraDB Cluster is based on the Percona Server database server and
provides a High Availability solution.
Percona XtraDB Cluster provides synchronous replication, supports
multi-master replication, parallel applying on slaves, automatic node
provisioning with primary focus on data consistency.

Percona recommends that all production deployments be protected with a support
contract (http://www.percona.com/mysql-support/) to ensure the highest uptime,
be eligible for hot fixes, and boost your team's productivity.

This package includes the Percona XtraDB Cluster binary
as well as related utilities to run and administer Percona XtraDB Cluster.

If you want to access and work with the database, you have to install
package "percona-xtradb-cluster-client" as well!

# ----------------------------------------------------------------------------
%package -n percona-xtradb-cluster-client
Summary:        Percona XtraDB Cluster - client package
Group:          Applications/Databases
Provides:       mysql-client MySQL-client MySQL Percona-XtraDB-Cluster-client mysql
Conflicts:      Percona-SQL-client-50 Percona-Server-client-51 Percona-Server-client-55 Percona-XtraDB-Cluster-client-55
Conflicts:      percona-xtradb-cluster-client-pro
Requires:       perl-DBI

%description -n percona-xtradb-cluster-client
Percona XtraDB Cluster is based on the Percona Server database server and
provides a High Availability solution.
Percona XtraDB Cluster provides synchronous replication, supports
multi-master replication, parallel applying on slaves, automatic node
provisioning with primary focus on data consistency.

Percona recommends that all production deployments be protected with a support
contract (http://www.percona.com/mysql-support/) to ensure the highest uptime,
be eligible for hot fixes, and boost your team's productivity.

This package contains the standard Percona XtraDB Cluster client and administration tools.

For a description of Percona XtraDB Cluster see
https://www.percona.com/mysql/software/percona-xtradb-cluster/

# ----------------------------------------------------------------------------
%package -n percona-xtradb-cluster-test
Requires:       percona-xtradb-cluster-client perl
Summary:        Percona XtraDB Cluster - Test suite
Group:          Applications/Databases
Provides:       mysql-test
Obsoletes:      mariadb-test
Requires:       perl(Socket), perl(Time::HiRes), perl(Data::Dumper), perl(Test::More), perl(Env)
Conflicts:      Percona-SQL-test-50 Percona-Server-test-51 Percona-Server-test-55 Percona-XtraDB-Cluster-test-55
Conflicts:      percona-xtradb-cluster-test-pro
AutoReqProv:    no

%description -n percona-xtradb-cluster-test
Percona XtraDB Cluster is based on the Percona Server database server and
provides a High Availability solution.
Percona XtraDB Cluster provides synchronous replication, supports
multi-master replication, parallel applying on slaves, automatic node
provisioning with primary focus on data consistency.

Percona recommends that all production deployments be protected with a support
contract (http://www.percona.com/mysql-support/) to ensure the highest uptime,
be eligible for hot fixes, and boost your team's productivity.

This package contains the Percona XtraDB Cluster regression test suite.

For a description of Percona XtraDB Cluster see
https://www.percona.com/mysql/software/percona-xtradb-cluster/

# ----------------------------------------------------------------------------
%package -n percona-xtradb-cluster-devel
Summary:        Percona XtraDB Cluster - Development header files and libraries
Group:          Applications/Databases
Provides:       mysql-devel
%if "%rhel" == "6"
Conflicts:      Percona-SQL-devel-50 Percona-Server-devel-51 Percona-Server-devel-55 Percona-XtraDB-Cluster-devel-55 /usr/bin/mysql_config
%else
Conflicts:      Percona-SQL-devel-50 Percona-Server-devel-51 Percona-Server-devel-55 Percona-XtraDB-Cluster-devel-55
%endif
Conflicts:      percona-xtradb-cluster-devel-pro

%description -n percona-xtradb-cluster-devel
Percona XtraDB Cluster is based on the Percona Server database server and
provides a High Availability solution.
Percona XtraDB Cluster provides synchronous replication, supports
multi-master replication, parallel applying on slaves, automatic node
provisioning with primary focus on data consistency.

Percona recommends that all production deployments be protected with a support
contract (http://www.percona.com/mysql-support/) to ensure the highest uptime,
be eligible for hot fixes, and boost your team's productivity.

This package contains the development header files and libraries necessary
to develop Percona XtraDB Cluster client applications.

For a description of Percona XtraDB Cluster see
https://www.percona.com/mysql/software/percona-xtradb-cluster/

# ----------------------------------------------------------------------------
%package -n percona-xtradb-cluster-shared
Summary:        Percona XtraDB Cluster - Shared libraries
Group:          Applications/Databases
Provides:       mysql-shared >= %{mysql_version} mysql-libs >= %{mysql_version}
Conflicts:      Percona-Server-shared-56
Conflicts:      Percona-Server-shared-57
Conflicts:      percona-xtradb-cluster-shared-pro
%if "%rhel" > "6" || "%amzn" == "2023"
#Provides:       mariadb-libs >= 5.5.37
Obsoletes:      mariadb-libs >= 5.5.37
%endif

%description -n percona-xtradb-cluster-shared
Percona XtraDB Cluster is based on the Percona Server database server and
provides a High Availability solution.
Percona XtraDB Cluster provides synchronous replication, supports
multi-master replication, parallel applying on slaves, automatic node
provisioning with primary focus on data consistency.

Percona recommends that all production deployments be protected with a support
contract (http://www.percona.com/mysql-suppport/) to ensure the highest uptime,
be eligible for hot fixes, and boost your team's productivity.

This package contains the shared libraries (*.so*) which certain languages
and applications need to dynamically load and use Percona XtraDB Cluster.

# ----------------------------------------------------------------------------
%ifarch x86_64
%if 0%{?compatlib}
%package -n percona-xtradb-cluster-shared-compat
Summary:        Shared compat libraries for Percona Server %{compatver}--%{percona_compatver} database client applications
Group:          Applications/Databases
Provides:       mysql-libs-compat = %{version}-%{release}
Provides:       mysql-libs-compat%{?_isa} = %{version}-%{release}
Provides:       MySQL-shared-compat%{?_isa} = %{version}-%{release}
%if 0%{?rhel} == 7 || 0%{?rhel} == 8
Provides:       libmysqlclient.so.18()(64bit)
Provides:       libmysqlclient.so.18(libmysqlclient_16)(64bit)
Provides:       libmysqlclient.so.18(libmysqlclient_18)(64bit)
Obsoletes:      mariadb-libs Percona-XtraDB-Cluster-shared-compat-57
Conflicts:      Percona-XtraDB-Cluster-shared-55
Conflicts:      Percona-XtraDB-Cluster-shared-56
Conflicts:      Percona-XtraDB-Cluster-shared-57
Conflicts:      Percona-XtraDB-Cluster-shared-compat-57
%endif

%description -n percona-xtradb-cluster-shared-compat
This package contains the shared compat libraries for Percona Server %{compatver}-%{percona_compatver} client
applications.
%endif
%endif


%package -n percona-xtradb-cluster-garbd
Summary:        Garbd component of Percona XtraDB Cluster
Group:          Applications/Databases
Provides:       garbd3 galera-garbd-57 galera-57-debuginfo
Requires:       %{distro_requires}
%if 0%{?systemd}
BuildRequires:  systemd
Requires(post):   systemd
Requires(preun):  systemd
Requires(postun): systemd
%else
Requires(post):   /sbin/chkconfig
Requires(preun):  /sbin/chkconfig
Requires(preun):  /sbin/service
%endif
Obsoletes:      galera-57-debuginfo galera-garbd-57
Conflicts:      percona-xtradb-cluster-garbd-pro

%description -n percona-xtradb-cluster-garbd
This package contains the garb binary and init scripts.

%package  -n   percona-xtradb-cluster-mysql-router
Summary:       Percona MySQL Router
Group:         Applications/Databases
Provides:      percona-xtradb-cluster-mysql-router = %{version}-%{release}
Obsoletes:     percona-xtradb-cluster-mysql-router < %{version}-%{release}
Obsoletes:     percona-mysql-router
Provides:      mysql-router
Conflicts:     percona-xtradb-cluster-mysql-router-pro

%description -n percona-xtradb-cluster-mysql-router
The Percona MySQL Router software delivers a fast, multi-threaded way of
routing connections from MySQL Clients to MySQL Servers.

%package   -n   percona-xtradb-cluster-mysql-router-devel
Summary:        Development header files and libraries for Percona MySQL Router
Group:          Applications/Databases
Provides:       percona-xtradb-cluster-mysql-router-devel = %{version}-%{release}
Obsoletes:      mysql-router-devel percona-mysql-router-devel
Conflicts:      percona-xtradb-cluster-mysql-router-devel-pro

%description -n percona-xtradb-cluster-mysql-router-devel
This package contains the development header files and libraries
necessary to develop Percona MySQL Router applications.

%package   -n   percona-xtradb-cluster-icu-data-files
Summary:        MySQL packaging of ICU data files

%description -n percona-xtradb-cluster-icu-data-files
This package contains ICU data files needer by MySQL regular expressions.


##############################################################################
%prep
%setup -n %{src_dir}
%if 0%{?rhel} == 9 || 0%{?rhel} == 10
# Ensure getpid is declared
grep -q unistd.h extra/coredumper/src/thread_lister.c || \
    sed -i '1i #include <unistd.h>' extra/coredumper/src/thread_lister.c
%endif
##############################################################################
%build


# Optional package files
touch optional-files-devel

RPM_OPT_FLAGS=
#
%if %{with tokudb}
RPM_OPT_FLAGS=
%else
RPM_OPT_FLAGS=$(echo ${RPM_OPT_FLAGS} | sed -e 's|-march=i386|-march=i686|g')
%endif
#
export PATH=${MYSQL_BUILD_PATH:-$PATH}
export CC=${MYSQL_BUILD_CC:-${CC:-gcc}}
export CXX=${MYSQL_BUILD_CXX:-${CXX:-g++}}
export CFLAGS=${MYSQL_BUILD_CFLAGS:-${CFLAGS:-$RPM_OPT_FLAGS -Wno-error=free-nonheap-object}}
export CXXFLAGS=${MYSQL_BUILD_CXXFLAGS:-${CXXFLAGS:-$RPM_OPT_FLAGS -felide-constructors -Wno-error=free-nonheap-object}}
export LDFLAGS=${MYSQL_BUILD_LDFLAGS:-${LDFLAGS:-}}

%if 0%{?rhel} == 8 || 0%{?rhel} == 9 || 0%{?amzn} >= 2023 || 0%{?rhel} == 10
export CMAKE=${MYSQL_BUILD_CMAKE:-${CMAKE:-/usr/bin/cmake}}
%else
export CMAKE=${MYSQL_BUILD_CMAKE:-${CMAKE:-/usr/bin/cmake3}}
%endif

export MAKE_JFLAG=${MYSQL_BUILD_MAKE_JFLAG:-${MAKE_JFLAG:-}}


if test "x$(uname -m)" = "xx86_64" && echo "%{_libdir}" | fgrep -vq lib64
then
    sed -i 's/lib64/lib/' "cmake/install_layout.cmake"
fi

# Download compat libs
%if 0%{?compatlib}
  %if 0%{?rhel} > 6
  (
    rm -rf percona-compatlib
    mkdir percona-compatlib
    pushd percona-compatlib
    wget %{compatsrc}
    rpm2cpio Percona-XtraDB-Cluster-shared-56-%{compatver}-%{percona_compatver}.1.el6.x86_64.rpm | cpio --extract --make-directories --verbose
    popd
  )
  %endif # 0%{?rhel} > 6
%endif # 0%{?compatlib}

mkdir pxc_extra
pushd pxc_extra
mkdir pxb-8.4
pushd pxb-8.4
yumdownloader percona-xtrabackup-84-8.4.0
rpm2cpio *.rpm | cpio --extract --make-directories --verbose
mv usr/bin ./
mv usr/lib64 ./
mv lib64 lib
mv usr/lib/private lib/
mv lib/xtrabackup/* lib/ || true
rm -rf lib/xtrabackup
rm -rf usr
rm -f *.rpm
popd

mkdir pxb-8.0
pushd pxb-8.0
yumdownloader percona-xtrabackup-80-8.0.35
rpm2cpio *.rpm | cpio --extract --make-directories --verbose
mv usr/bin ./
mv usr/lib64 ./
mv lib64 lib
mv usr/lib/private lib/
mv lib/xtrabackup/* lib/
rm -rf lib/xtrabackup
rm -rf usr
rm -f *.rpm

popd
popd

# Build debug mysqld and libmysqld.a
mkdir debug
(
  cd debug
  # Attempt to remove any optimisation flags from the debug build
  CFLAGS=`echo " ${CFLAGS} " | \
            sed -e 's/ -unroll2 / /' \
%if 0%{?amzn} == 2023
                -e 's/-Wall -Werror=format-security//' \
                -e 's/-Werror//' \
%else
    %if 0%{?rhel} < 9
                -e 's/ -O[0-9]* / /' \
                -e 's/-Wp,-D_FORTIFY_SOURCE=2/ -Wno-missing-field-initializers -Wno-error/' \
    %else
                -e 's/-D_FORTIFY_SOURCE=3/-D_FORTIFY_SOURCE=3 -Wno-error=stringop-overread -Wno-error=stringop-overflow -Wno-error=free-nonheap-object -Wno-error=stringop-truncation -Wno-error=maybe-uninitialized -Wno-error=odr/' \
    %endif
%endif
                -e 's/ -ip / /' \
                -e 's/^ //' \
                -e 's/ $//'`
  CXXFLAGS=`echo " ${CXXFLAGS} " | \
            sed -e 's/ -unroll2 / /' \
%if 0%{?amzn} == 2023
                -e 's/-D_FORTIFY_SOURCE=2/-D_FORTIFY_SOURCE=2 -Wno-error=stringop-overread -Wno-error=stringop-overflow -Wno-error=free-nonheap-object -Wno-error=stringop-truncation -Wno-error=maybe-uninitialized -Wno-error=odr/' \
%else
    %if 0%{?rhel} < 9
                -e 's/ -O[0-9]* / /' \
                -e 's/-Wp,-D_FORTIFY_SOURCE=2/ -Wno-missing-field-initializers -Wno-error/' \
    %else
                -e 's/-D_FORTIFY_SOURCE=3/-D_FORTIFY_SOURCE=3 -Wno-error=stringop-overread -Wno-error=stringop-overflow -Wno-error=free-nonheap-object -Wno-error=stringop-truncation -Wno-error=maybe-uninitialized -Wno-error=odr/' \
    %endif
%endif
                -e 's/ -ip / /' \
                -e 's/^ //' \
                -e 's/ $//'`
  # XXX: MYSQL_UNIX_ADDR should be in cmake/* but mysql_version is included before
  # XXX: install_layout so we can't just set it based on INSTALL_LAYOUT=RPM
  ${CMAKE} ../ -DBUILD_CONFIG=mysql_release -DINSTALL_LAYOUT=RPM \
           -DDOWNLOAD_BOOST=1 -DWITH_BOOST=build-ps/boost \
           -DWITH_PACKAGE_FLAGS=OFF \
           -DCMAKE_BUILD_TYPE=Debug -DCMAKE_INSTALL_PREFIX=%{_prefix} \
           -DCMAKE_C_FLAGS="$CFLAGS" \
           -DCMAKE_CXX_FLAGS="$CXXFLAGS" \
           -DWITH_EMBEDDED_SERVER=OFF \
           -DWITH_INNODB_MEMCACHED=ON \
           -DUSE_LD_LLD=0 \
           -DWITH_AUTHENTICATION_CLIENT_PLUGINS=1 \
           -DWITH_CURL=system \
%if 0%{?systemd}
           -DWITH_SYSTEMD=OFF \
%endif
           -DENABLE_DTRACE=OFF \
           -DWITH_SSL=system \
           -DWITH_ZLIB=bundled \
           -DWITH_READLINE=system \
           -DWITHOUT_TOKUDB=ON \
           -DINSTALL_MYSQLSHAREDIR=share/percona-xtradb-cluster \
           -DINSTALL_SUPPORTFILESDIR=share/percona-xtradb-cluster \
           -DMYSQL_UNIX_ADDR="/var/lib/mysql/mysql.sock" \
           -DFEATURE_SET="%{feature_set}" \
           -DCOMPILATION_COMMENT="%{compilation_comment_debug}" \
           -DWITH_WSREP=ON \
           -DWITH_PERCONA_TELEMETRY=ON \
           -DWITH_LDAP=system \
           -DWITH_INNODB_DISALLOW_WRITES=ON \
           -DWITH_EMBEDDED_SERVER=0 \
           -DWITH_EMBEDDED_SHARED_LIBRARY=0 \
           -DWITH_INNODB_MEMCACHED=1 \
           -DWITH_ZSTD=bundled \
%if 0%{?add_fido_plugins}
           -DWITH_FIDO=bundled \
%else
           -DWITH_FIDO=none \
%endif
           -DWITH_UNIT_TESTS=0 \
           -DWITH_SCALABILITY_METRICS=ON \
           -DMYSQL_SERVER_SUFFIX=".%{rel}" \
%if 0%{?rhel} > 8
           -DWITH_LTO=ON \
%endif
           %{?mecab_option} \
           -DWITH_PAM=ON  %{TOKUDB_FLAGS} %{TOKUDB_DEBUG_ON} %{ROCKSDB_FLAGS}
  make %{?_smp_mflags}
)
# Build full release
mkdir release
(
  cd release
  # XXX: MYSQL_UNIX_ADDR should be in cmake/* but mysql_version is included before
  # XXX: install_layout so we can't just set it based on INSTALL_LAYOUT=RPM
  ${CMAKE} ../ -DBUILD_CONFIG=mysql_release -DINSTALL_LAYOUT=RPM \
           %{?pgo:-DFPROFILE_GENERATE=1} \
           -DDOWNLOAD_BOOST=1 -DWITH_BOOST=build-ps/boost \
           -DWITH_PACKAGE_FLAGS=OFF \
           -DCMAKE_BUILD_TYPE=RelWithDebInfo  -DCMAKE_INSTALL_PREFIX=%{_prefix} \
           -DMINIMAL_RELWITHDEBINFO=OFF \
           -DCMAKE_C_FLAGS="$CFLAGS" \
           -DCMAKE_CXX_FLAGS="$CXXFLAGS" \
           -DWITH_EMBEDDED_SERVER=OFF \
           -DWITH_INNODB_MEMCACHED=ON \
           -DUSE_LD_LLD=0 \
           -DWITH_AUTHENTICATION_CLIENT_PLUGINS=1 \
           -DWITH_CURL=system \
%if 0%{?systemd}
           -DWITH_SYSTEMD=OFF \
%endif
           -DENABLE_DTRACE=OFF \
           -DWITH_SSL=system \
           -DWITH_ZLIB=bundled \
           -DWITH_READLINE=system \
           -DWITHOUT_TOKUDB=ON \
           -DINSTALL_MYSQLSHAREDIR=share/percona-xtradb-cluster \
           -DINSTALL_SUPPORTFILESDIR=share/percona-xtradb-cluster \
           -DMYSQL_UNIX_ADDR="/var/lib/mysql/mysql.sock" \
           -DFEATURE_SET="%{feature_set}" \
           -DCOMPILATION_COMMENT="%{compilation_comment_release}" \
           -DWITH_WSREP=ON \
           -DWITH_PERCONA_TELEMETRY=ON \
           -DWITH_LDAP=system \
           -DWITH_INNODB_DISALLOW_WRITES=ON \
           -DWITH_EMBEDDED_SERVER=0 \
           -DWITH_EMBEDDED_SHARED_LIBRARY=0 \
           -DWITH_INNODB_MEMCACHED=1 \
           -DWITH_ZSTD=bundled \
%if 0%{?add_fido_plugins}
           -DWITH_FIDO=bundled \
%else
           -DWITH_FIDO=none \
%endif
           -DWITH_UNIT_TESTS=0 \
           -DWITH_SCALABILITY_METRICS=ON \
%if 0%{?rhel} > 8
           -DWITH_LTO=ON \
%endif
           %{?mecab_option} \
           -DMYSQL_SERVER_SUFFIX=".%{rel}" \
           -DWITH_PAM=ON  %{TOKUDB_FLAGS} %{TOKUDB_DEBUG_OFF} %{ROCKSDB_FLAGS}
  make %{?_smp_mflags}
)

# PGO second pass: rebuild the release tree with profile data.
# Enabled by default. Disable with: rpmbuild --define 'without_pgo 1'
%if 0%{?pgo}
(
  # Run MTR load to generate .gcda profile data
  pushd release
  make run-profile-suite
  rm -r $(readlink mysql-test/var)
  popd

  # Rebuild release with -DFPROFILE_USE=1
  rm -rf release
  mkdir release && pushd release
  ${CMAKE} ../ -DBUILD_CONFIG=mysql_release -DINSTALL_LAYOUT=RPM \
           -DFPROFILE_USE=1 \
           -DDOWNLOAD_BOOST=1 -DWITH_BOOST=build-ps/boost \
           -DWITH_PACKAGE_FLAGS=OFF \
           -DCMAKE_BUILD_TYPE=RelWithDebInfo  -DCMAKE_INSTALL_PREFIX=%{_prefix} \
           -DMINIMAL_RELWITHDEBINFO=OFF \
           -DCMAKE_C_FLAGS="$CFLAGS" \
           -DCMAKE_CXX_FLAGS="$CXXFLAGS" \
           -DWITH_EMBEDDED_SERVER=OFF \
           -DWITH_INNODB_MEMCACHED=ON \
           -DUSE_LD_LLD=0 \
           -DWITH_AUTHENTICATION_CLIENT_PLUGINS=1 \
           -DWITH_CURL=system \
%if 0%{?systemd}
           -DWITH_SYSTEMD=OFF \
%endif
           -DENABLE_DTRACE=OFF \
           -DWITH_SSL=system \
           -DWITH_ZLIB=bundled \
           -DWITH_READLINE=system \
           -DWITHOUT_TOKUDB=ON \
           -DINSTALL_MYSQLSHAREDIR=share/percona-xtradb-cluster \
           -DINSTALL_SUPPORTFILESDIR=share/percona-xtradb-cluster \
           -DMYSQL_UNIX_ADDR="/var/lib/mysql/mysql.sock" \
           -DFEATURE_SET="%{feature_set}" \
           -DCOMPILATION_COMMENT="%{compilation_comment_release}" \
           -DWITH_WSREP=ON \
           -DWITH_PERCONA_TELEMETRY=ON \
           -DWITH_LDAP=system \
           -DWITH_INNODB_DISALLOW_WRITES=ON \
           -DWITH_EMBEDDED_SERVER=0 \
           -DWITH_EMBEDDED_SHARED_LIBRARY=0 \
           -DWITH_INNODB_MEMCACHED=1 \
           -DWITH_ZSTD=bundled \
%if 0%{?add_fido_plugins}
           -DWITH_FIDO=bundled \
%else
           -DWITH_FIDO=none \
%endif
           -DWITH_UNIT_TESTS=0 \
           -DWITH_SCALABILITY_METRICS=ON \
%if 0%{?rhel} > 8
           -DWITH_LTO=ON \
%endif
           %{?mecab_option} \
           -DMYSQL_SERVER_SUFFIX=".%{rel}" \
           -DWITH_PAM=ON  %{TOKUDB_FLAGS} %{TOKUDB_DEBUG_OFF} %{ROCKSDB_FLAGS}
  make %{?_smp_mflags}
  popd
)
%endif # pgo

# For the debuginfo extraction stage, some source files are not located in the release
# and debug dirs, but in the source dir. Make a link there to avoid errors in the
# strip phase.
for f in lexyy.c pars0grm.c pars0grm.y pars0lex.l
do
    for d in debug release
    do
        ln -s "../../../%{src_dir}/storage/innobase/pars/$f" "$d/storage/innobase/"
    done
done

# Use the build root for temporary storage of the shared libraries.
RBR=$RPM_BUILD_ROOT

# Clean up the BuildRoot first
[ "$RBR" != "/" ] && [ -d "$RBR" ] && rm -rf "$RBR";

# For gcc builds, include libgcc.a in the devel subpackage (BUG 4921).  This
# needs to be during build phase as $CC is not set during install.
if "$CC" -v 2>&1 | grep '^gcc.version' >/dev/null 2>&1
then
  libgcc=`$CC $CFLAGS --print-libgcc-file`
  if [ -f $libgcc ]
  then
    mkdir -p $RBR%{_libdir}/mysql
  fi
fi

mkdir -p "$(dirname $RPM_BUILD_DIR/%{_libdir})"
mv $RBR%{_libdir} $RPM_BUILD_DIR/%{_libdir}

#pushd percona-xtradb-cluster-galera
#  scons %{?_smp_mflags}  revno=%{galera_revision} version=%{galera_version} psi=1 boost_pool=0 libgalera_smm.so %{scons_arch} %{scons_args}
#  scons %{?_smp_mflags}  revno=%{galera_revision} version=%{galera_version} boost_pool=0 garb/garbd %{scons_arch} %{scons_args}
#popd


##############################################################################
%install
# Disable core dumps for the whole %%install script.
# Only EL8 is affected (older dwz/debugedit), so keep core dumps elsewhere.
%if 0%{?rhel} == 8
ulimit -c 0
%endif

%ifarch x86_64
  %if 0%{?compatlib}
  # Install compat libs
    %if 0%{?rhel} > 6
      install -D -m 0755 percona-compatlib/usr/lib64/libmysqlclient.so.18.1.0 %{buildroot}%{_libdir}/mysql/libmysqlclient.so.18.1.0
      install -D -m 0755 percona-compatlib/usr/lib64/libmysqlclient_r.so.18.1.0 %{buildroot}%{_libdir}/mysql/libmysqlclient_r.so.18.1.0
    %endif # 0%{?rhel} > 6
  %endif # 0%{?compatlib}
%endif
mkdir -p %{buildroot}%{_bindir}/
cp -r pxc_extra %{buildroot}%{_bindir}/

RBR=$RPM_BUILD_ROOT
MBD=$RPM_BUILD_DIR/%{src_dir}

# Move back the libdir from BUILD dir to BUILDROOT
mkdir -p "$(dirname $RBR%{_libdir})"
mv $RPM_BUILD_DIR/%{_libdir} $RBR%{_libdir}

# Ensure that needed directories exists
install -d $RBR%{_sysconfdir}/{logrotate.d,init.d}
install -d $RBR/var/lib/mysql
install -d $RBR/var/lib/mysql-files
install -d $RBR/var/lib/mysql-keyring
install -d $RBR%{_datadir}/mysql-test
install -d $RBR/etc/mysql/certs
# install -d $RBR%{_datadir}/percona-xtradb-cluster/SELinux/RHEL4
install -d $RBR%{_includedir}
install -d $RBR%{_libdir}
install -d $RBR%{_mandir}
install -d $RBR%{_sbindir}
install -d $RBR%{_libdir}/mysql/plugin
install -d -m 0755 %{buildroot}/var/run/mysqld
install -d -m 0755 %{buildroot}/var/run/mysqlrouter
install -d -m 0755 %{buildroot}/var/log/mysqlrouter

# SElinux
pushd $MBD/build-ps/rpm/selinux
make -f /usr/share/selinux/devel/Makefile
install -D -m 0644 $MBD/build-ps/rpm/selinux/percona-xtradb-cluster.pp %{buildroot}%{_datadir}/percona-xtradb-cluster/selinux/percona-xtradb-cluster.pp
install -D -m 0644 $MBD/build-ps/rpm/selinux/wsrep-sst-xtrabackup-v2.pp %{buildroot}%{_datadir}/percona-xtradb-cluster/selinux/wsrep-sst-xtrabackup-v2.pp
popd
# SElinux END

(
  cd $MBD/release
  make DESTDIR=$RBR benchdir_root=%{_datadir} install
)

# Install all binaries
(
  cd $MBD/release
  make DESTDIR=$RBR install
)

# Install logrotate and autostart
install -m 644 $MBD/release/support-files/mysql-log-rotate $RBR%{_sysconfdir}/logrotate.d/mysql
install -D -m 0644 $MBD/build-ps/rpm/mysqld.cnf %{buildroot}%{_sysconfdir}/my.cnf
install -d %{buildroot}%{_sysconfdir}/my.cnf.d
%if 0%{?systemd}
  install -D -m 0755 $MBD/build-ps/rpm/mysql-systemd $RBR%{_bindir}/mysql-systemd
  install -D -m 0644 $MBD/build-ps/rpm/mysql.service $RBR%{_unitdir}/mysql.service
  install -D -m 0644 $MBD/build-ps/rpm/mysql@.service $RBR%{_unitdir}/mysql@.service
  install -D -m 0644 $MBD/build-ps/rpm/mysql.bootstrap $RBR%{_sysconfdir}/sysconfig/mysql.bootstrap
  install -D -m 0644 $MBD/build-ps/rpm/clustercheck.socket $RBR%{_unitdir}/clustercheck.socket
  install -D -m 0644 $MBD/build-ps/rpm/clustercheck@.service $RBR%{_unitdir}/clustercheck@.service
  install -D -m 0644 $MBD/scripts/clustercheck.cnf.example $RBR%{_datadir}/mysql/clustercheck.cnf.example
%else
  install -m 755 $MBD/release/support-files/mysql.server $RBR%{_sysconfdir}/init.d/mysql
%endif

%if 0%{?systemd}
%else
install -D -p -m 0755 packaging/rpm-common/mysqlrouter.init %{buildroot}%{_sysconfdir}/init.d/mysqlrouter
%endif
install -D -p -m 0644 packaging/rpm-common/mysqlrouter.conf.in %{buildroot}%{_sysconfdir}/mysqlrouter/mysqlrouter.conf

#
%{__rm} -f $RBR/%{_prefix}/README
%if %{with tokudb}
%{__rm} -f $RBR/%{_prefix}/README.md
%{__rm} -f $RBR/%{_prefix}/COPYING.AGPLv3
%{__rm} -f $RBR/%{_prefix}/COPYING.GPLv2
%{__rm} -f $RBR/%{_prefix}/PATENTS
%endif
%{__rm} -f $RBR/usr/include/kmip.h
%{__rm} -f $RBR/usr/include/kmippp.h
%{__rm} -f $RBR/usr/lib/libkmip.a
%{__rm} -f $RBR/usr/lib/libkmippp.a
%{__rm} -f $RBR/usr/lib/libkmipclient.a
%{__rm} -f $RBR/usr/lib/libkmipcore.a
%{__rm} -f $RBR/usr/lib/libgalera_smm.so
%{__rm} -f $RBR/usr/share/garb-systemd
%{__rm} -f $RBR/usr/share/garb.cnf
%{__rm} -f $RBR/usr/share/garb.service
%{__rm} -rf $RBR/usr/man
%{__rm} -rf $RBR/usr/doc
#
install -d $RBR%{_sysconfdir}/ld.so.conf.d
echo %{_libdir}/mysql > $RBR%{_sysconfdir}/ld.so.conf.d/percona-xtradb-cluster-shared-%{version}-%{_arch}.conf
%if 0%{?systemd} == 0
ln -s %{_sysconfdir}/init.d/mysql $RBR%{_sbindir}/rcmysql
%endif

install -d $RBR%{_bindir}

%if %{WITH_TCMALLOC}
install -m 644 "%{malloc_lib_source}" \
  "$RBR%{_libdir}/mysql/%{malloc_lib_target}"
%endif

rm -f $RBR%{_mandir}/man1/make_win_bin_dist.1*
rm -f $RBR%{_bindir}/ps_tokudb_admin
rm -f $RBR%{_bindir}/ps-admin
rm -rf $RBR/usr/cmake/coredumper-relwithdebinfo.cmake
rm -rf $RBR/usr/cmake/coredumper.cmake

%if 0%{?systemd}
  rm -rf $RBR%{_sysconfdir}/init.d/mysql
%endif


install -d $RBR%{_sysconfdir}/{init.d,sysconfig}
install -m 644 $MBD/%{galera_src_dir}/garb/files/garb.cnf \
    $RBR%{_sysconfdir}/sysconfig/garb
install -d "$RBR/%{_bindir}"
install -d "$RBR/%{_libdir}"
install -d "$RBR/%{_sharedstatedir}/galera"

%if 0%{?systemd}
  install -D -m 644 $MBD/%{galera_src_dir}/garb/files/garb.service \
    $RBR/%{_unitdir}/garb.service
  install -m 755 $MBD/%{galera_src_dir}/garb/files/garb-systemd \
    $RBR/%{_bindir}/garb-systemd
%else
  install -m 755 $MBD/%{galera_src_dir}/garb/files/garb.sh \
    $RBR%{_sysconfdir}/init.d/garb
%endif

#install -m 755 "$MBD/%{galera_src_dir}/garb/garbd" \
#  "$RBR/%{_bindir}/"
install -d "$RBR/%{_libdir}/galera4"
install -m 755 "$MBD/release/%{galera_src_dir}/libgalera_smm.so" \
  "$RBR/%{_libdir}/galera4/"
ln -s "galera4/libgalera_smm.so" "$RBR/%{_libdir}/"

install -d $RBR%{galera_docs}
install -m 644 $MBD/%{galera_src_dir}/COPYING                     \
    $RBR%{galera_docs}/COPYING
install -m 644 $MBD/%{galera_src_dir}/README                      \
    $RBR%{galera_docs}/README
install -m 644 $MBD/%{galera_src_dir}/asio/LICENSE_1_0.txt    \
    $RBR%{galera_docs}/LICENSE.asio

install -d $RBR%{galera_docs2}
install -m 644 $MBD/%{galera_src_dir}/COPYING                     \
    $RBR%{galera_docs2}/COPYING
install -m 644 $MBD/%{galera_src_dir}/README                      \
    $RBR%{galera_docs2}/README

install -d $RBR%{_mandir}/man8
install -m 644 $MBD/%{galera_src_dir}/man/garbd.8  \
    $RBR%{_mandir}/man8/garbd.8
%{__rm} -rf $RBR/usr/man
install -d $RBR%{_libdir}/mysql
#%if 0%{?mecab}
#    mv $RBR%{_libdir}/mecab $RBR%{_libdir}/mysql
#%endif

# Clean up MTR core dumps that may have landed under mysql-test/ during
# the PGO run-profile-suite pass. Core files embed the buildroot path
# (from crashed mysqld's environment), which trips check-buildroot on
# EL8/EL10 with:
#     Found '/.../BUILDROOT/...' in installed files; aborting
# Match both PID-suffixed dumps (core.[0-9]*, when core_uses_pid is on)
# and the bare "core" filename (the default kernel.core_pattern), since
# neither is a legitimately-shipped mysql-test source file.
find $RBR \( -name 'core.[0-9]*' -o -name 'core' \) -type f -delete || true

##############################################################################
#  Post processing actions, i.e. when installed
##############################################################################

%pre -n percona-xtradb-cluster-server

if [ -x %{_bindir}/my_print_defaults ]
then
  mysql_datadir=`%{_bindir}/my_print_defaults server mysqld | grep '^--datadir=' | sed -n 's/--datadir=//p' | tail -n 1`
  PID_FILE_PATT=`%{_bindir}/my_print_defaults server mysqld | grep '^--pid-file=' | sed -n 's/--pid-file=//p' | sort -u`
fi
if [ -z "$mysql_datadir" ]
then
  mysql_datadir=%{mysqldatadir}
fi
if [ -z "$PID_FILE_PATT" ]
then
  PID_FILE_PATT="$mysql_datadir/*.pid"
fi

installed=`rpm -qf $(which mysqld 2>/dev/null) 2> /dev/null`
version=`rpm -q --queryformat='%{VERSION}' "$installed" 2>&1`
need_version='5.7.19'
UPDATE_REQUIRES='false'
if [[ $version < $need_version ]]; then
  UPDATE_REQUIRES='true'
fi
if [ $? -eq 0 -a -n "$installed" ]; then
  vendor=`rpm -q --queryformat='%{VENDOR}' "$installed" 2>&1`
  version=`rpm -q --queryformat='%{VERSION}' "$installed" 2>&1`
  myoldvendor='%{mysql_old_vendor}'
  myvendor_2='%{mysql_vendor_2}'
  myvendor='%{mysql_vendor}'
  perconaservervendor='%{percona_server_vendor}'
  myversion='%{mysql_version}'

  old_family=`echo $version \
    | sed -n -e 's,^\([1-9][0-9]*\.[0-9][0-9]*\)\..*$,\1,p'`
  new_family=`echo $myversion \
    | sed -n -e 's,^\([1-9][0-9]*\.[0-9][0-9]*\)\..*$,\1,p'`

  [ -z "$vendor" ] && vendor='<unknown>'
  [ -z "$old_family" ] && old_family="<unrecognized version $version>"
  [ -z "$new_family" ] && new_family="<bad package specification: version $myversion>"

  error_text=
  if [ "$vendor" != "$myoldvendor" \
    -a "$vendor" != "$myvendor_2" \
    -a "$vendor" != "$myvendor" \
    -a "$vendor" != "$perconaservervendor" ]; then
    error_text="$error_text
The current MySQL server package is provided by a different
vendor ($vendor) than $myoldvendor, $myvendor_2,
$myvendor, or $perconaservervendor.
Some files may be installed to different locations, including log
files and the service startup script in %{_sysconfdir}/init.d/.
"
  fi

  if [ "$old_family" != "$new_family" ]; then
    error_text="$error_text
Upgrading directly from MySQL $old_family to MySQL $new_family may not
be safe in all cases.  A manual dump and restore using mysqldump is
recommended.  It is important to review the MySQL manual's Upgrading
section for version-specific incompatibilities.
"
  fi

  if [ -n "$error_text" ]; then
    cat <<HERE >&2

******************************************************************
A MySQL server package ($installed) is installed.
$error_text
A manual upgrade is required.

- Ensure that you have a complete, working backup of your data and my.cnf
  files
- Shut down the MySQL server cleanly
- Remove the existing MySQL packages.  Usually this command will
  list the packages you should remove:
  rpm -qa | grep -i '^mysql-'

  You may choose to use 'rpm --nodeps -ev <package-name>' to remove
  the package which contains the mysqlclient shared library.  The
  library will be reinstalled by the MySQL-shared-compat package.
- Install the new MySQL packages supplied by $myvendor
- Ensure that the MySQL server is started
- Run the 'mysql_upgrade' program

This is a brief description of the upgrade process.  Important details
can be found in the MySQL manual, in the Upgrading section.
******************************************************************
HERE
    exit 1
  fi
fi

# We assume that if there is exactly one ".pid" file,
# it contains the valid PID of a running MySQL server.
NR_PID_FILES=`ls -1 $PID_FILE_PATT 2>/dev/null | wc -l`
case $NR_PID_FILES in
        0 ) SERVER_TO_START=''  ;;  # No "*.pid" file == no running server
        1 ) SERVER_TO_START='true' ;;
        * ) SERVER_TO_START=''      # Situation not clear
            SEVERAL_PID_FILES=true ;;
esac
# That logic may be debated: We might check whether it is non-empty,
# contains exactly one number (possibly a PID), and whether "ps" finds it.
# OTOH, if there is no such process, it means a crash without a cleanup -
# is that a reason not to start a new server after upgrade?

NEW_VERSION=%{mysql_version}-%{release}
STATUS_FILE=$mysql_datadir/RPM_UPGRADE_MARKER
# The "pre" section code is also run on a first installation,
# when there  is no data directory yet. Protect against error messages.
if [ -d $mysql_datadir ] ; then
    if [ -n "$SERVER_TO_START" ] ; then
        # There is only one PID file, race possibility ignored
        echo "PID file:"                           >> $STATUS_FILE
        ls -l   $PID_FILE_PATT                     >> $STATUS_FILE
        cat     $PID_FILE_PATT                     >> $STATUS_FILE
        echo                                       >> $STATUS_FILE
        echo "Server process:"                     >> $STATUS_FILE
        ps -fp `cat $PID_FILE_PATT`                >> $STATUS_FILE
        echo                                       >> $STATUS_FILE
        echo "SERVER_TO_START=$SERVER_TO_START"    >> $STATUS_FILE
        echo "UPDATE_REQUIRES=$UPDATE_REQUIRES"    >> $STATUS_FILE
    else
        # Take a note we checked it ...
        echo "UPDATE_REQUIRES=$UPDATE_REQUIRES"    >> $STATUS_FILE
        echo "PID file:"                           >> $STATUS_FILE
        ls -l   $PID_FILE_PATT                     >> $STATUS_FILE 2>&1
    fi
fi
# Shut down a previously installed server first
# Note we *could* make that depend on $SERVER_TO_START, but we rather don't,
# so a "stop" is attempted even if there is no PID file.
# (Maybe the "stop" doesn't work then, but we might fix that in itself.)

if [ -x %{_sysconfdir}/init.d/mysql ] ; then
        %{_sysconfdir}/init.d/mysql stop > /dev/null 2>&1
        echo "Giving mysqld 5 seconds to exit nicely"
        sleep 5
fi
# ----------------------------------------------------------------------
# Create a MySQL user and group. Do not report any problems if it already
# exists.
# ----------------------------------------------------------------------
groupadd -r %{mysqld_group} 2> /dev/null || true
useradd -M -r -d $mysql_datadir -s /bin/bash -c "MySQL server" \
  -g %{mysqld_group} %{mysqld_user} 2> /dev/null || true
# The user may already exist, make sure it has the proper group nevertheless
# (BUG#12823)
usermod -g %{mysqld_group} %{mysqld_user} 2> /dev/null || true

if [ "$1" = 1 ]; then
  if [ -f %{_sysconfdir}/my.cnf ]; then
    timestamp=$(date '+%Y%m%d-%H%M')
    cp %{_sysconfdir}/my.cnf \
    %{_sysconfdir}/my.cnf.rpmsave-${timestamp}
  fi
fi


%post -n percona-xtradb-cluster-server

if [ X${PERCONA_DEBUG} == X1 ]; then
        set -x
fi
if [ ! -e /var/log/mysqld.log ]; then
    /usr/bin/install -m0640 -o %{mysqld_user} -g %{mysqld_group} /dev/null /var/log/mysqld.log
fi
%if 0%{?systemd}
  %systemd_post mysql
%endif

if [ -d /etc/percona-xtradb-cluster.conf.d ]; then
    CONF_EXISTS=$(grep "percona-xtradb-cluster.conf.d" /etc/my.cnf | wc -l)
    if [ ${CONF_EXISTS} = 0 ]; then
        echo "!includedir /etc/percona-xtradb-cluster.conf.d/" >> /etc/my.cnf
    fi
fi

            cnflog=$(/usr/bin/my_print_defaults mysqld|grep -c log-error)
          if [ $cnflog = 0 -a -f /etc/my.cnf ]; then
              sed -i "/^\[mysqld\]$/a log-error=/var/log/mysqld.log" /etc/my.cnf
          fi
          cnfpid=$(/usr/bin/my_print_defaults mysqld|grep -c pid-file)
          if [ $cnfpid = 0 -a -f /etc/my.cnf ]; then
              sed -i "/^\[mysqld\]$/a pid-file=/var/run/mysqld/mysqld.pid" /etc/my.cnf
          fi

if [ -x %{_bindir}/my_print_defaults ]
then
  mysql_datadir=`%{_bindir}/my_print_defaults server mysqld | grep '^--datadir=' | sed -n 's/--datadir=//p' | tail -n 1`
fi
if [ -z "$mysql_datadir" ]
then
  mysql_datadir=%{mysqldatadir}
fi
# ----------------------------------------------------------------------
# Change permissions so that the user that will run the MySQL daemon
# owns all database files.
# ----------------------------------------------------------------------
chown -R %{mysqld_user}:%{mysqld_group} $mysql_datadir
NEW_VERSION=%{mysql_version}-%{release}
STATUS_FILE=$mysql_datadir/RPM_UPGRADE_MARKER

if [ -f $STATUS_FILE ] ; then
        SERVER_TO_START=`grep '^SERVER_TO_START=' $STATUS_FILE | cut -c17-`
        UPDATE_REQUIRES=`grep '^UPDATE_REQUIRES=' $STATUS_FILE | cut -c17-`
        rm -f $STATUS_FILE
else
        SERVER_TO_START=''
        UPDATE_REQUIRES=''
fi
if [ $1 -eq 1 ]; then

# ----------------------------------------------------------------------
# Create data directory if needed, check whether upgrade or install
# ----------------------------------------------------------------------
if [ ! -d $mysql_datadir ] ; then mkdir -m 755 $mysql_datadir; fi
fi

%if 0%{?systemd}
  %tmpfiles_create mysql.conf
%endif
# ----------------------------------------------------------------------
# Make MySQL start/shutdown automatically when the machine does it.
# ----------------------------------------------------------------------
# NOTE: This still needs to be debated. Should we check whether these links
# for the other run levels exist(ed) before the upgrade?
# use chkconfig on Enterprise Linux and newer SuSE releases
%if 0%{?systemd}
  %systemd_post mysql
  /usr/bin/systemctl enable mysql >/dev/null 2>&1 || :
%else
if [ -x /sbin/chkconfig ] ; then
        /sbin/chkconfig --add mysql
# use insserv for older SuSE Linux versions
elif [ -x /sbin/insserv ] ; then
        /sbin/insserv %{_sysconfdir}/init.d/mysql
fi
%endif

# ----------------------------------------------------------------------
# Upgrade databases if needed would go here - but it cannot be automated yet
# ----------------------------------------------------------------------

# ----------------------------------------------------------------------
# Change permissions again to fix any new files.
# ----------------------------------------------------------------------
chown -R %{mysqld_user}:%{mysqld_group} $mysql_datadir

# ----------------------------------------------------------------------
# Fix permissions for the permission database so that only the user
# can read them.
# ----------------------------------------------------------------------
#if [ ! -d $mysql_datadir/mysql ] ; then mkdir -m 755 $mysql_datadir/mysql; fi
#chmod -R og-rw $mysql_datadir/mysql

# ----------------------------------------------------------------------
# install SELinux files - but don't override existing ones
# ----------------------------------------------------------------------
SETARGETDIR=/etc/selinux/targeted/src/policy
SEDOMPROG=$SETARGETDIR/domains/program
SECONPROG=$SETARGETDIR/file_contexts/program
if [ -f /etc/redhat-release ] \
 && (grep -q "Red Hat Enterprise Linux .. release 4" /etc/redhat-release \
 || grep -q "CentOS release 4" /etc/redhat-release) ; then
  echo
  echo
  echo 'Notes regarding SELinux on this platform:'
  echo '========================================='
  echo
  echo 'The default policy might cause server startup to fail because it is'
  echo 'not allowed to access critical files.  In this case, please update'
  echo 'your installation.'
  echo
  echo 'The default policy might also cause inavailability of SSL related'
  echo 'features because the server is not allowed to access /dev/random'
  echo 'and /dev/urandom. If this is a problem, please do the following:'
  echo
  echo '  1) install selinux-policy-targeted-sources from your OS vendor'
  echo '  2) add the following two lines to '$SEDOMPROG/mysqld.te':'
  echo '       allow mysqld_t random_device_t:chr_file read;'
  echo '       allow mysqld_t urandom_device_t:chr_file read;'
  echo '  3) cd to '$SETARGETDIR' and issue the following command:'
  echo '       make load'
  echo
  echo
fi

# ----------------------------------------------------------------------
# install PXC specific SELinux files
# ----------------------------------------------------------------------
/usr/sbin/semodule -i %{_datadir}/percona-xtradb-cluster/selinux/percona-xtradb-cluster.pp >/dev/null 2>&1 || :
/usr/sbin/semodule -i %{_datadir}/percona-xtradb-cluster/selinux/wsrep-sst-xtrabackup-v2.pp >/dev/null 2>&1 || :
semanage port -a -t mysqld_port_t  -p tcp 4568
# Let's setup mysqld_t in permissive mode, even if SELinux is in enforcing mode.
# User will switch it back to enforcing if needed after checking audit logs.
semanage permissive -a  mysqld_t


if [ -x sbin/restorecon ] ; then
  sbin/restorecon -R var/lib/mysql
fi
if [ "$UPDATE_REQUIRES" = "true" ] ; then
echo " * Please execute the following operations to get the full cluster updated:"
echo " - Upgrade each node to current PXC version (5.7.19+)"
echo "       mysql -uroot -p < /usr/share/percona-xtradb-cluster/pxc_cluster_view.sql"
echo " - Restart each cluster node, one node at a time:"
echo "       service mysql restart"
fi
# Was the server running before the upgrade? If so, restart the new one.
if [ "$SERVER_TO_START" = "true" ] ; then
%if 0%{?systemd}

# Check %postun

%else
# Restart in the same way that mysqld will be started normally.
if [ -x %{_sysconfdir}/init.d/mysql ] ; then
  %{_sysconfdir}/init.d/mysql start
fi
%endif
  echo "Giving mysqld 5 seconds to start"
  sleep 5
fi

%if 0%{?rhel} >= 8 || 0%{?amzn} == 2023
install -d -m 2775 -o mysql -g percona-telemetry %{pxc_telemetry}
chcon -t mysqld_db_t %{pxc_telemetry}
chcon -u system_u %{pxc_telemetry}
%endif

tfn=$(/usr/bin/mktemp -p "$(/usr/bin/mktemp -d /tmp/XXXXXXXX)" call-home.XXXXXX.sh)
cp %SOURCE999 /tmp/ 2>/dev/null || :
bash $tfn -f "PRODUCT_FAMILY_PXC" -v %{mysql_version}-%{percona_server_version}-%{rpm_release} -d "PACKAGE" &>/dev/null || :
chgrp percona-telemetry /usr/local/percona/telemetry_uuid &>/dev/null || :
chmod 664 /usr/local/percona/telemetry_uuid &>/dev/null || :
rm -f $tfn

echo "Percona XtraDB Cluster is distributed with several useful UDFs from Percona Toolkit."
echo "Run the following commands to create these functions:"
echo "mysql -e \"CREATE FUNCTION fnv1a_64 RETURNS INTEGER SONAME 'libfnv1a_udf.so'\""
echo "mysql -e \"CREATE FUNCTION fnv_64 RETURNS INTEGER SONAME 'libfnv_udf.so'\""
echo "mysql -e \"CREATE FUNCTION murmur_hash RETURNS INTEGER SONAME 'libmurmur_udf.so'\""
echo "See  http://www.percona.com/doc/percona-server/8.0/management/udf_percona_toolkit.html for more details"

#echo "Thank you for installing the MySQL Community Server! For Production
#systems, we recommend MySQL Enterprise, which contains enterprise-ready
#software, intelligent advisory services, and full production support with
#scheduled service packs and more.  Visit www.mysql.com/enterprise for more
#information."

%preun -n percona-xtradb-cluster-server

if [ $1 = 0 ] ; then
%if 0%{?systemd}
    serv=$(/usr/bin/systemctl list-units | grep 'mysql@.*.service' | grep 'active running' | head -1 | awk '{ print $1 }')
    if [[ -n ${serv:-} ]] && /usr/bin/systemctl is-active $serv;then
        %systemd_preun $serv
    else
        %systemd_preun mysql
    fi
%else
        # Stop MySQL before uninstalling it
        if [ -x %{_sysconfdir}/init.d/mysql ] ; then
                %{_sysconfdir}/init.d/mysql stop > /dev/null
                if [ -x /sbin/chkconfig ] ; then
                        /sbin/chkconfig --del mysql
                elif [ -x /sbin/insserv ] ; then
                        /sbin/insserv -r %{_sysconfdir}/init.d/mysql
                fi
        fi
%endif
fi

%triggerpostun -n percona-xtradb-cluster-server -- MySQL-server-community

# Setup: We renamed this package, so any existing "server-community"
#   package will be removed when this "server" is installed.
# Problem: RPM will first run the "pre" and "post" sections of this script,
#   and only then the "preun" of that old community server.
#   But this "preun" includes stopping the server and uninstalling the service,
#   "chkconfig --del mysql" which removes the symlinks to the start script.
# Solution: *After* the community server got removed, restart this server
#   and re-install the service.
#
# For information about triggers in spec files, see the Fedora docs:
#   http://docs.fedoraproject.org/en-US/Fedora_Draft_Documentation/0.1/html/RPM_Guide/ch10s02.html
# For all details of this code, see the "pre" and "post" sections.

# There are users who deviate from the default file system layout.
# Check local settings to support them.
if [ -x %{_bindir}/my_print_defaults ]
then
  mysql_datadir=`%{_bindir}/my_print_defaults server mysqld | grep '^--datadir=' | sed -n 's/--datadir=//p' | tail -n 1`
fi
if [ -z "$mysql_datadir" ]
then
  mysql_datadir=%{mysqldatadir}
fi
NEW_VERSION=%{mysql_version}-%{release}

%if 0%{?systemd}
if [ -x %{_bindir}/systemctl ] ; then
        %{_bindir}/systemctl enable mysql >/dev/null 2>&1
fi
%else
if [ -x /sbin/chkconfig ] ; then
        /sbin/chkconfig --add mysql
# use insserv for older SuSE Linux versions
elif [ -x /sbin/insserv ] ; then
        /sbin/insserv %{_sysconfdir}/init.d/mysql
fi
%endif

# Was the server running before the upgrade? If so, restart the new one.
if [ "$SERVER_TO_START" = "true" ] ; then
# Restart in the same way that mysqld will be started normally.
%if 0%{?systemd}
        if [ -x %{_bindir}/systemctl ] ; then
                %{_bindir}/systemctl start mysql
                echo "Giving mysqld 5 seconds to start"
                sleep 5
        fi
%else
        if [ -x %{_sysconfdir}/init.d/mysql ] ; then
                %{_sysconfdir}/init.d/mysql start
                echo "Giving mysqld 5 seconds to start"
                sleep 5
        fi
%endif
fi

echo "Trigger 'postun --community' finished at `date`"        >> $STATUS_HISTORY
echo                                             >> $STATUS_HISTORY
echo "====="                                     >> $STATUS_HISTORY
if [ "$1" = 0 ]; then
  if [ -f %{_sysconfdir}/my.cnf ]; then
    cp %{_sysconfdir}/my.cnf \
    %{_sysconfdir}/my.cnf.rpmsave
  fi
fi

%pre -n percona-xtradb-cluster-mysql-router
/usr/sbin/groupadd -r mysqlrouter >/dev/null 2>&1 || :
/usr/sbin/useradd -M -N -g mysqlrouter -r -d /var/lib/mysqlrouter -s /bin/false \
    -c "Percona MySQL Router" mysqlrouter >/dev/null 2>&1 || :

%post -n percona-xtradb-cluster-mysql-router
/sbin/ldconfig
%if 0%{?systemd}
%systemd_post mysqlrouter.service
%else
/sbin/chkconfig --add mysqlrouter
%endif # systemd

%preun -n percona-xtradb-cluster-mysql-router
%if 0%{?systemd}
%systemd_preun mysqlrouter.service
%else
if [ "$1" = 0 ]; then
    /sbin/service mysqlrouter stop >/dev/null 2>&1 || :
    /sbin/chkconfig --del mysqlrouter
fi
%endif # systemd

%postun -n percona-xtradb-cluster-mysql-router
/sbin/ldconfig
%if 0%{?systemd}
%systemd_postun_with_restart mysqlrouter.service
%else
if [ $1 -ge 1 ]; then
    /sbin/service mysqlrouter condrestart >/dev/null 2>&1 || :
fi
%endif # systemd
# ----------------------------------------------------------------------
# Clean up the BuildRoot after build is done
# ----------------------------------------------------------------------
%clean
[ "$RPM_BUILD_ROOT" != "/" ] && [ -d $RPM_BUILD_ROOT ] \
  && rm -rf $RPM_BUILD_ROOT;

##############################################################################
#  Files section
##############################################################################
# Empty section for metapackage
%files

# Empty section for metapackage
%files -n percona-xtradb-cluster-full

%files -n percona-xtradb-cluster-server
%defattr(-,root,root,0755)

%if %{defined license_files_server}
%doc %{license_files_server}
%endif
%doc release/Docs/INFO_SRC
%doc release/Docs/INFO_BIN
%doc Docs/README-wsrep
#%doc release/support-files/wsrep.cnf

%doc %attr(644, root, man) %{_mandir}/man1/innochecksum.1*
%doc %attr(644, root, root) %{_mandir}/man1/ibd2sdi.1*
%doc %attr(644, root, man) %{_mandir}/man1/my_print_defaults.1*
%doc %attr(644, root, man) %{_mandir}/man1/myisam_ftdump.1*
%doc %attr(644, root, man) %{_mandir}/man1/myisamchk.1*
%doc %attr(644, root, man) %{_mandir}/man1/myisamlog.1*
%doc %attr(644, root, man) %{_mandir}/man1/myisampack.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysqld_multi.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysqld_safe.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysqldumpslow.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysql_secure_installation.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysqlman.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysql.server.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysql_tzinfo_to_sql.1*
%doc %attr(644, root, man) %{_mandir}/man1/perror.1*
%doc %attr(644, root, man) %{_mandir}/man1/comp_err.1*
#%%doc %%attr(644, root, man) %%{_mandir}/man1/resolve_stack_dump.1*
#%%doc %%attr(644, root, man) %%{_mandir}/man1/resolveip.1*
%doc %attr(644, root, man) %{_mandir}/man8/mysqld.8*

%attr(755, root, root) %{_bindir}/pxc_extra/*
%attr(755, root, root) %{_bindir}/clustercheck
%attr(755, root, root) %{_bindir}/pyclustercheck
%attr(755, root, root) %{_bindir}/innochecksum
%attr(755, root, root) %{_bindir}/ibd2sdi
%attr(755, root, root) %{_bindir}/comp_err
%attr(755, root, root) %{_bindir}/my_print_defaults
%attr(755, root, root) %{_bindir}/myisam_ftdump
%attr(755, root, root) %{_bindir}/myisamchk
%attr(755, root, root) %{_bindir}/myisamlog
%attr(755, root, root) %{_bindir}/myisampack
%attr(755, root, root) %{_bindir}/mysql_secure_installation
%attr(755, root, root) %{_bindir}/mysql_tzinfo_to_sql
%attr(755, root, root) %{_bindir}/mysqld_safe
%attr(755, root, root) %{_bindir}/mysqld_multi
%attr(755, root, root) %{_bindir}/mysqldumpslow
%attr(755, root, root) %{_bindir}/mysqltest
%attr(755, root, root) %{_bindir}/perror
%attr(755, root, root) %{_bindir}/mysql_migrate_keyring
%attr(755, root, root) %{_bindir}/mysql_keyring_encryption_test
%attr(755, root, root) %{_bindir}/create_id_token
#%%attr(755, root, root) %%{_bindir}/resolve_stack_dump
#%%attr(755, root, root) %%{_bindir}/resolveip
%attr(755, root, root) %{_bindir}/wsrep_sst_common
%attr(755, root, root) %{_bindir}/wsrep_sst_xtrabackup-v2
%attr(755, root, root) %{_bindir}/wsrep_sst_clone
%attr(755, root, root) %{_bindir}/ps_mysqld_helper
# Explicit %attr() mode not applicaple to symlink
%attr(755, root, root) %{_bindir}/mysql_test_event_tracking

%attr(755, root, root) %{_sbindir}/mysqld
%attr(755, root, root) %{_sbindir}/mysqld-debug
%dir %{_libdir}/mysql/private
%attr(755, root, root) %{_libdir}/mysql/private/libprotobuf-lite.so.*
%attr(755, root, root) %{_libdir}/mysql/private/libprotobuf.so.*
%attr(755, root, root) %{_libdir}/mysql/private/libfido2.so.1.*
# This is a symlink
%{_libdir}/mysql/private/libfido2.so.1
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_bad_any_cast_impl.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_bad_optional_access.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_bad_variant_access.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_base.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_city.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_civil_time.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_cord_internal.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_cord.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_cordz_functions.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_cordz_handle.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_cordz_info.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_cordz_sample_token.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_crc32c.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_crc_cord_state.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_crc_cpu_detect.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_crc_internal.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_debugging_internal.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_demangle_internal.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_die_if_null.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_examine_stack.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_exponential_biased.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_failure_signal_handler.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_flags_commandlineflag_internal.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_flags_commandlineflag.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_flags_config.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_flags_internal.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_flags_marshalling.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_flags_parse.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_flags_private_handle_accessor.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_flags_program_name.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_flags_reflection.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_flags.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_flags_usage_internal.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_flags_usage.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_graphcycles_internal.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_hash.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_hashtablez_sampler.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_int128.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_kernel_timeout_internal.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_leak_check.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_entry.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_flags.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_globals.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_initialize.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_internal_check_op.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_internal_conditions.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_internal_format.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_internal_globals.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_internal_log_sink_set.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_internal_message.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_internal_nullguard.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_internal_proto.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_severity.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_log_sink.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_low_level_hash.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_malloc_internal.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_periodic_sampler.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_random_distributions.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_random_internal_distribution_test_util.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_random_internal_platform.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_random_internal_pool_urbg.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_random_internal_randen_hwaes_impl.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_random_internal_randen_hwaes.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_random_internal_randen_slow.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_random_internal_randen.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_random_internal_seed_material.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_random_seed_gen_exception.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_random_seed_sequences.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_raw_hash_set.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_raw_logging_internal.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_scoped_set_env.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_spinlock_wait.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_stacktrace.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_statusor.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_status.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_strerror.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_str_format_internal.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_strings_internal.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_strings.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_string_view.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_symbolize.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_synchronization.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_throw_delegate.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_time.so
%attr(755, root, root) %{_libdir}/mysql/private/libabsl_time_zone.so

%if 0%{?systemd} == 0
%attr(755, root, root) %{_sbindir}/rcmysql
%endif
%attr(644, root, root) %{_libdir}/mysql/plugin/daemon_example.ini

%attr(755, root, root) %{_libdir}/mysql/plugin/*.so*
%attr(755, root, root) %{_libdir}/mysql/plugin/debug/*.so*

%if 0%{?mecab}
%{_libdir}/mysql/mecab
%endif

%dir %attr(755, root, root) %{_datadir}/percona-xtradb-cluster

%if %{WITH_TCMALLOC}
%attr(755, root, root) %{_libdir}/mysql/%{malloc_lib_target}
%endif

%attr(644, root, root) %config(noreplace,missingok) %{_sysconfdir}/logrotate.d/mysql
%dir %attr(751, mysql, mysql) /var/lib/mysql
%dir %attr(750, mysql, mysql) /var/lib/mysql-files
%dir %attr(750, mysql, mysql) /var/lib/mysql-keyring
%dir %attr(755, mysql, mysql) /etc/mysql/certs
%dir %attr(755, mysql, mysql) /var/run/mysqld
%if 0%{?systemd}
%attr(644, root, root) %{_unitdir}/mysql.service
%attr(644, root, root) %{_unitdir}/mysql@.service
%attr(644, root, root) %{_unitdir}/clustercheck.socket
%attr(644, root, root) %{_unitdir}/clustercheck@.service
%attr(644, root, root) %{_datadir}/mysql/clustercheck.cnf.example
%attr(644, root, root) %config(noreplace,missingok) %{_sysconfdir}/sysconfig/mysql.bootstrap
%attr(755, root, root) %{_bindir}/mysql-systemd
%else
%attr(755, root, root) %{_sysconfdir}/init.d/mysql
%endif
%attr(0755,nobody,nobody) %dir %{_sharedstatedir}/galera
# This is a symlink
%{_libdir}/libgalera_smm.so
%{_libdir}/galera4/libgalera_smm.so
%attr(755, root, root) %{_libdir}/mysql/libgalera_smm.so
%attr(0755,root,root) %dir %{galera_docs}
%doc %attr(0644,root,root) %{galera_docs}/COPYING
%doc %attr(0644,root,root) %{galera_docs}/README
%doc %attr(0644,root,root) %{galera_docs}/LICENSE.asio
%config(noreplace) %{_sysconfdir}/my.cnf
%dir %{_sysconfdir}/my.cnf.d

%attr(644, root, root) %{_datadir}/percona-xtradb-cluster/audit_log_filter_linux_install.sql
%attr(644, root, root) %{_datadir}/percona-xtradb-cluster/dictionary.txt
%attr(644, root, root) %{_datadir}/percona-xtradb-cluster/messages_to_clients.txt
%attr(644, root, root) %{_datadir}/percona-xtradb-cluster/messages_to_error_log.txt
%attr(644, root, root) %{_datadir}/percona-xtradb-cluster/mysql-log-rotate
%attr(644, root, root) %{_datadir}/percona-xtradb-cluster/mysql.server
%attr(644, root, root) %{_datadir}/percona-xtradb-cluster/mysqld_multi.server
%attr(644, root, root) %{_datadir}/percona-xtradb-cluster/install_rewriter.sql
%attr(644, root, root) %{_datadir}/percona-xtradb-cluster/uninstall_rewriter.sql
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/charsets/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/bulgarian/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/czech/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/danish/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/dutch/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/english/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/estonian/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/french/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/german/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/greek/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/hungarian/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/italian/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/japanese/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/korean/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/norwegian-ny/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/norwegian/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/polish/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/portuguese/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/romanian/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/russian/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/serbian/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/slovak/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/spanish/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/swedish/
%attr(755, root, root) %{_datadir}/percona-xtradb-cluster/ukrainian/

%dir %attr(755, root, root) %{_datadir}/percona-xtradb-cluster/selinux
%attr(644, root, root) %{_datadir}/percona-xtradb-cluster/selinux/percona-xtradb-cluster.pp
%attr(644, root, root) %{_datadir}/percona-xtradb-cluster/selinux/wsrep-sst-xtrabackup-v2.pp

# ----------------------------------------------------------------------------
%files -n percona-xtradb-cluster-client

%defattr(-, root, root, 0755)
%attr(755, root, root) %{_bindir}/mysql
%attr(755, root, root) %{_bindir}/mysqladmin
%attr(755, root, root) %{_bindir}/mysqlbinlog
%attr(755, root, root) %{_bindir}/mysqlcheck
%attr(755, root, root) %{_bindir}/mysqldump
%attr(755, root, root) %{_bindir}/mysqlimport
%attr(755, root, root) %{_bindir}/mysqlshow
%attr(755, root, root) %{_bindir}/mysqlslap
%attr(755, root, root) %{_bindir}/mysql_config_editor

%doc %attr(644, root, man) %{_mandir}/man1/mysql.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysqladmin.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysqlbinlog.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysqlcheck.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysqldump.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysqlimport.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysqlshow.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysqlslap.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysql_config_editor.1*

# ----------------------------------------------------------------------------
%files -n percona-xtradb-cluster-devel
%defattr(-, root, root, 0755)
%doc %attr(644, root, man) %{_mandir}/man1/mysql_config.1*
%attr(755, root, root) %{_bindir}/mysql_config
%dir %attr(755, root, root) %{_includedir}/mysql
%dir %attr(755, root, root) %{_libdir}/mysql
%{_includedir}/mysql/*
%{_datadir}/aclocal/mysql.m4
%{_libdir}/pkgconfig/*
%{_libdir}/mysql/libperconaserverclient*.a
%{_libdir}/mysql/libmysqlservices.a

# ----------------------------------------------------------------------------
%files -n percona-xtradb-cluster-shared
%defattr(-, root, root, 0755)
%{_sysconfdir}/ld.so.conf.d/percona-xtradb-cluster-shared-%{version}-%{_arch}.conf
# Shared libraries (omit for architectures that don't support them)
%{_libdir}/mysql/libperconaserver*.so*
#coredumper
%attr(755, root, root) %{_includedir}/coredumper/coredumper.h
%attr(755, root, root) /usr/lib/libcoredumper.a

# ----------------------------------------------------------------------------
%files -n percona-xtradb-cluster-garbd
%defattr(-,root,root,-)
%config(noreplace,missingok) %{_sysconfdir}/sysconfig/garb
%attr(0755,nobody,nobody) %dir %{_sharedstatedir}/galera
%if 0%{?systemd}
    %attr(0644, root, root) %{_unitdir}/garb.service
    %attr(0755,root,root) %{_bindir}/garb-systemd
%else
    %attr(0755,root,root) %{_sysconfdir}/init.d/garb
%endif
%attr(0755,root,root) %{_bindir}/garbd
%doc %attr(0644,root,root) %{galera_docs2}/COPYING
%doc %attr(0644,root,root) %{galera_docs2}/README
%doc %attr(644, root, man) %{_mandir}/man8/garbd.8*

%post -n percona-xtradb-cluster-garbd
%if 0%{?systemd}
  %systemd_post garb
%endif

%preun -n percona-xtradb-cluster-garbd
%if 0%{?systemd}
    %systemd_preun garb
%endif

%postun -n percona-xtradb-cluster-garbd
%if 0%{?systemd}
    %systemd_postun_with_restart garb
%endif
# ----------------------------------------------------------------------------
%ifarch x86_64
%if 0%{?compatlib}
%files -n percona-xtradb-cluster-shared-compat
%defattr(-, root, root, -)
%doc %{?license_files_server}
%dir %attr(755, root, root) %{_libdir}/mysql
%attr(644, root, root) %{_sysconfdir}/ld.so.conf.d/*
%{_libdir}/mysql/libmysqlclient.so.%{compatlib}.*
%{_libdir}/mysql/libmysqlclient_r.so.%{compatlib}.*
%endif
%endif

%post -n percona-xtradb-cluster-shared
/sbin/ldconfig

%postun -n percona-xtradb-cluster-shared
/sbin/ldconfig

%ifarch x86_64
%if 0%{?compatlib}
%post -n percona-xtradb-cluster-shared-compat
for lib in libmysqlclient{.so.18.0.0,.so.18,_r.so.18.0.0,_r.so.18}; do
if [ ! -f %{_libdir}/mysql/${lib} ]; then
  ln -s libmysqlclient.so.18.1.0 %{_libdir}/mysql/${lib};
fi
done
/sbin/ldconfig

%postun -n percona-xtradb-cluster-shared-compat
for lib in libmysqlclient{.so.18.0.0,.so.18,_r.so.18.0.0,_r.so.18}; do
if [ -h %{_libdir}/mysql/${lib} ]; then
  rm -f %{_libdir}/mysql/${lib};
fi
done
/sbin/ldconfig
%endif
%endif

%postun -n percona-xtradb-cluster-server

%if 0%{?systemd}
if [ $1 -eq 0 ];then
    echo "Postinstall actions for mysql.service"
    %systemd_postun mysql.service
else
    serv=$(/usr/bin/systemctl list-units | grep 'mysql@.*.service' | grep 'active running' | head -1 | awk '{ print $1 }')
    numint=0
    if [[ -n ${serv:-} ]] && /usr/bin/systemctl is-active $serv;then
        mysql_data=`%{_bindir}/my_print_defaults server mysqld | grep '^--datadir=' | sed -n 's/--datadir=//p' | tail -n 1`
        if [[ -z ${mysql_data:-} ]];then
            echo "Unable to parse datadir with my_print_defaults, defaulting to /var/lib/mysql"
            mysql_data="/var/lib/mysql"
        fi
        numint=$(grep -c 'member:' $mysql_data/gvwstate.dat)
        if %{_bindir}/mysql -e 'select 1' &>/dev/null;then
            echo "$numint nodes currently up in the cluster primary component"
        else
            echo "Node is in non-PRIM, with $numint nodes in gvwstate.dat"
            numint=0
        fi
        if [[ $numint -gt 1 ]];then
            if [[ $serv != 'mysql@bootstrap.service' ]];then
                %systemd_postun_with_restart $serv
            else
                echo "Not bootstrapping with $(( numint-1 )) nodes already in cluster PC"
                echo "Restarting with mysql.service in its stead"
                %if 0%{?rhel} < 9
                    %systemd_postun
                %endif
                /usr/bin/systemctl stop mysql@bootstrap.service
                /usr/bin/systemctl start mysql.service
            fi
        elif [[ $numint -eq 1 ]];then
                # This doesn't second guess administrator for bootstrapping!
                echo "$numint nodes up, restarting $serv after upgrade"
                %systemd_postun_with_restart $serv
        else
            echo "Automatic restart after upgrade not feasible"
            echo "Restart manually after upgrade"
        fi
    else
        %systemd_postun_with_restart mysql
    fi
fi
%endif
%if 0%{?rhel} >= 8 || 0%{?amzn} == 2023
rm -rf %{pxc_telemetry}
%endif

# ----------------------------------------------------------------------------
%files -n percona-xtradb-cluster-test
%defattr(-, root, root, 0755)
%attr(-, root, root) %{_datadir}/mysql-test
%attr(755, root, root) %{_bindir}/mysql_client_test
%attr(755, root, root) %{_bindir}/mysqlxtest
%attr(755, root, root) %{_bindir}/mysqltest_safe_process


%files -n percona-xtradb-cluster-mysql-router
%defattr(-, root, root, -)
%doc router/README.router  router/LICENSE.router
%dir %{_sysconfdir}/mysqlrouter
%config(noreplace) %{_sysconfdir}/mysqlrouter/mysqlrouter.conf
%attr(644, root, root) %config(noreplace,missingok) %{_sysconfdir}/logrotate.d/mysqlrouter
%{_bindir}/mysqlrouter
%{_bindir}/mysqlrouter_keyring
%{_bindir}/mysqlrouter_plugin_info
%{_bindir}/mysqlrouter_passwd
%doc %attr(644, root, man) %{_mandir}/man1/mysqlrouter.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysqlrouter_passwd.1*
%doc %attr(644, root, man) %{_mandir}/man1/mysqlrouter_plugin_info.1*
%if 0%{?systemd}
%else
%{_sysconfdir}/init.d/mysqlrouter
%endif
%{_libdir}/mysqlrouter/private/libmysqlharness.so.*
%{_libdir}/mysqlrouter/private/libmysqlharness_stdx.so.*
%{_libdir}/mysqlrouter/private/libmysqlharness_tls.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter_connection_pool.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter_http.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter_http_auth_backend.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter_http_auth_realm.so.*
%{_libdir}/mysqlrouter/private/libprotobuf-lite.so.*
%{_libdir}/mysqlrouter/private/libabsl_*.so
%{_libdir}/mysqlrouter/private/libmysqlrouter_io_component.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter_metadata_cache.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter_mysqlxmessages.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter_routing.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter_destination_status.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter_routing_connections.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter_cluster.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter_http_server.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter_mysql.so.*
%{_libdir}/mysqlrouter/private/libmysqlrouter_utils.so.*

%dir %{_libdir}/mysqlrouter
%dir %{_libdir}/mysqlrouter/private
%{_libdir}/mysqlrouter/*.so*
%dir %attr(755, mysqlrouter, mysqlrouter) /var/log/mysqlrouter
%dir %attr(755, mysqlrouter, mysqlrouter) /var/run/mysqlrouter


%files -n percona-xtradb-cluster-icu-data-files
%defattr(-, root, root, -)
%doc %{?license_files_server}
%dir %attr(755, root, root) %{_libdir}/mysql/private/icudt77l
%{_libdir}/mysql/private/icudt77l/*.icu
%{_libdir}/mysql/private/icudt77l/brkitr


##############################################################################
# The spec file changelog only includes changes made to the spec file
# itself - note that they must be ordered by date (important when
# merging BK trees)
##############################################################################
%changelog
* Thu Jun 16 2016 Evgeniy Patlan <evgeniy.patlan@percona.com>

- Build galera with pxc as galera becomes submodule

* Thu May 26 2016 Evgeniy Patlan <evgeniy.patlan@percona.com>

- Returned metapackage build and update PXB dependency

* Mon May 23 2016 Evgeniy Patlan <evgeniy.patlan@percona.com>

- Fix dependency names due to naming changes for galera

* Tue May  3 2016 Evgeniy Patlan <evgeniy.patlan@percona.com>

- Add compat rpm (BLD-414)

* Thu Oct 01 2015 Raghavendra Prabhu <raghavendra.prabhu@percona.com>

- Merge updates from Percona Server spec file.

* Thu Jul 23 2015 Raghavendra Prabhu <raghavendra.prabhu@percona.com>

- Merge updates from Percona Server spec file.

* Sat Aug 30 2014 Raghavendra Prabhu <raghavendra.prabhu@percona.com>

- Add packaging for systemd and related changes.

* Mon May 26 2014 Tomislav Plavcic <tomislav.plavcic@percona.com>

- Added packaging changes regarding TokuDB

* Fri Apr 25 2014 Tomislav Plavcic <tomislav.plavcic@percona.com>

- Added Audit Log and Scalability Metrics plugin binaries

* Thu Feb 10 2011 Ignacio Nin <ignacio.nin@percona.com>

- Removed lines which prevented -debuginfo packages from being built.

* Tue Nov 23 2010 Jonathan Perkin <jonathan.perkin@oracle.com>

- EXCEPTIONS-CLIENT has been deleted, remove it from here too
- Support MYSQL_BUILD_MAKE_JFLAG environment variable for passing
  a '-j' argument to make.

* Mon Nov 1 2010 Georgi Kodinov <georgi.godinov@oracle.com>

- Added test authentication (WL#1054) plugin binaries

* Wed Oct 6 2010 Georgi Kodinov <georgi.godinov@oracle.com>

- Added example external authentication (WL#1054) plugin binaries

* Wed Aug 11 2010 Joerg Bruehe <joerg.bruehe@oracle.com>

- With a recent spec file cleanup, names have changed: A "-community" part was dropped.
  Reflect that in the "Obsoletes" specifications.
- Add a "triggerpostun" to handle the uninstall of the "-community" server RPM.
- This fixes bug#55015 "MySQL server is not restarted properly after RPM upgrade".

* Tue Jun 15 2010 Joerg Bruehe <joerg.bruehe@sun.com>

- Change the behaviour on installation and upgrade:
  On installation, do not autostart the server.
  *Iff* the server was stopped before the upgrade is started, this is taken as a
  sign the administrator is handling that manually, and so the new server will
  not be started automatically at the end of the upgrade.
  The start/stop scripts will still be installed, so the server will be started
  on the next machine boot.
  This is the 5.5 version of fixing bug#27072 (RPM autostarting the server).

* Tue Jun 1 2010 Jonathan Perkin <jonathan.perkin@oracle.com>

- Implement SELinux checks from distribution-specific spec file.

* Wed May 12 2010 Jonathan Perkin <jonathan.perkin@oracle.com>

- Large number of changes to build using CMake
- Introduce distribution-specific RPMs
- Drop debuginfo, build all binaries with debug/symbols
- Remove __os_install_post, use native macro
- Remove _unpackaged_files_terminate_build, make it an error to have
  unpackaged files
- Remove cluster RPMs

* Wed Mar 24 2010 Joerg Bruehe <joerg.bruehe@sun.com>

- Add "--with-perfschema" to the configure options.

* Mon Mar 22 2010 Joerg Bruehe <joerg.bruehe@sun.com>

- User "usr/lib*" to allow for both "usr/lib" and "usr/lib64",
  mask "rmdir" return code 1.
- Remove "ha_example.*" files from the list, they aren't built.

* Wed Mar 17 2010 Joerg Bruehe <joerg.bruehe@sun.com>

- Fix a wrong path name in handling the debug plugins.

* Wed Mar 10 2010 Joerg Bruehe <joerg.bruehe@sun.com>

- Take the result of the debug plugin build and put it into the optimized tree,
  so that it becomes part of the final installation;
  include the files in the packlist. Part of the fixes for bug#49022.

* Mon Mar 01 2010 Joerg Bruehe <joerg.bruehe@sun.com>

- Set "Oracle and/or its affiliates" as the vendor and copyright owner,
  accept upgrading from packages showing MySQL or Sun as vendor.

* Fri Feb 12 2010 Joerg Bruehe <joerg.bruehe@sun.com>

- Formatting changes:
  Have a consistent structure of separator lines and of indentation
  (8 leading blanks => tab).
- Introduce the variable "src_dir".
- Give the environment variables "MYSQL_BUILD_CC(CXX)" precedence
  over "CC" ("CXX").
- Drop the old "with_static" argument analysis, this is not supported
  in 5.1 since ages.
- Introduce variables to control the handlers individually, as well
  as other options.
- Use the new "--with-plugin" notation for the table handlers.
- Drop handling "/etc/rc.d/init.d/mysql", the switch to "/etc/init.d/mysql"
  was done back in 2002 already.
- Make "--with-zlib-dir=bundled" the default, add an option to disable it.
- Add missing manual pages to the file list.
- Improve the runtime check for "libgcc.a", protect it against being tried
  with the Intel compiler "icc".

* Mon Jan 11 2010 Joerg Bruehe <joerg.bruehe@sun.com>

- Change RPM file naming:
  - Suffix like "-m2", "-rc" becomes part of version as "_m2", "_rc".
  - Release counts from 1, not 0.

* Wed Dec 23 2009 Joerg Bruehe <joerg.bruehe@sun.com>

- The "semisync" plugin file name has lost its introductory "lib",
  adapt the file lists for the subpackages.
  This is a part missing from the fix for bug#48351.
- Remove the "fix_privilege_tables" manual, it does not exist in 5.5
  (and likely, the whole script will go, too).

* Mon Nov 16 2009 Joerg Bruehe <joerg.bruehe@sun.com>

- Fix some problems with the directives around "tcmalloc" (experimental),
  remove erroneous traces of the InnoDB plugin (that is 5.1 only).

* Tue Oct 06 2009 Magnus Blaudd <mvensson@mysql.com>

- Removed mysql_fix_privilege_tables

* Fri Oct 02 2009 Alexander Nozdrin <alexander.nozdrin@sun.com>

- "mysqlmanager" got removed from version 5.4, all references deleted.

* Fri Aug 28 2009 Joerg Bruehe <joerg.bruehe@sun.com>

- Merge up from 5.1 to 5.4: Remove handling for the InnoDB plugin.

* Thu Aug 27 2009 Joerg Bruehe <joerg.bruehe@sun.com>

- This version does not contain the "Instance manager", "mysqlmanager":
  Remove it from the spec file so that packaging succeeds.

* Mon Aug 24 2009 Jonathan Perkin <jperkin@sun.com>

- Add conditionals for bundled zlib and innodb plugin

* Fri Aug 21 2009 Jonathan Perkin <jperkin@sun.com>

- Install plugin libraries in appropriate packages.
- Disable libdaemon_example and ftexample plugins.

* Thu Aug 20 2009 Jonathan Perkin <jperkin@sun.com>

- Update variable used for mysql-test suite location to match source.

* Fri Nov 07 2008 Joerg Bruehe <joerg@mysql.com>

- Correct yesterday's fix, so that it also works for the last flag,
  and fix a wrong quoting: un-quoted quote marks must not be escaped.

* Thu Nov 06 2008 Kent Boortz <kent.boortz@sun.com>

- Removed "mysql_upgrade_shell"
- Removed some copy/paste between debug and normal build

* Thu Nov 06 2008 Joerg Bruehe <joerg@mysql.com>

- Modify CFLAGS and CXXFLAGS such that a debug build is not optimized.
  This should cover both gcc and icc flags.  Fixes bug#40546.

* Fri Aug 29 2008 Kent Boortz <kent@mysql.com>

- Removed the "Federated" storage engine option, and enabled in all

* Tue Aug 26 2008 Joerg Bruehe <joerg@mysql.com>

- Get rid of the "warning: Installed (but unpackaged) file(s) found:"
  Some generated files aren't needed in RPMs:
  - the "sql-bench/" subdirectory
  Some files were missing:
  - /usr/share/aclocal/mysql.m4  ("devel" subpackage)
  - Manual "mysqlbug" ("server" subpackage)
  - Program "innochecksum" and its manual ("server" subpackage)
  - Manual "mysql_find_rows" ("client" subpackage)
  - Script "mysql_upgrade_shell" ("client" subpackage)
  - Program "ndb_cpcd" and its manual ("ndb-extra" subpackage)
  - Manuals "ndb_mgm" + "ndb_restore" ("ndb-tools" subpackage)

* Mon Mar 31 2008 Kent Boortz <kent@mysql.com>

- Made the "Federated" storage engine an option
- Made the "Cluster" storage engine and sub packages an option

* Wed Mar 19 2008 Joerg Bruehe <joerg@mysql.com>

- Add the man pages for "ndbd" and "ndb_mgmd".

* Mon Feb 18 2008 Timothy Smith <tim@mysql.com>

- Require a manual upgrade if the alread-installed mysql-server is
  from another vendor, or is of a different major version.

* Wed May 02 2007 Joerg Bruehe <joerg@mysql.com>

- "ndb_size.tmpl" is not needed any more,
  "man1/mysql_install_db.1" lacked the trailing '*'.

* Sat Apr 07 2007 Kent Boortz <kent@mysql.com>

- Removed man page for "mysql_create_system_tables"

* Wed Mar 21 2007 Daniel Fischer <df@mysql.com>

- Add debug server.

* Mon Mar 19 2007 Daniel Fischer <df@mysql.com>

- Remove Max RPMs; the server RPMs contain a mysqld compiled with all
  features that previously only were built into Max.

* Fri Mar 02 2007 Joerg Bruehe <joerg@mysql.com>

- Add several man pages for NDB which are now created.

* Fri Jan 05 2007 Kent Boortz <kent@mysql.com>

- Put back "libmygcc.a", found no real reason it was removed.

- Add CFLAGS to gcc call with --print-libgcc-file, to make sure the
  correct "libgcc.a" path is returned for the 32/64 bit architecture.

* Mon Dec 18 2006 Joerg Bruehe <joerg@mysql.com>

- Fix the move of "mysqlmanager" to section 8: Directory name was wrong.

* Thu Dec 14 2006 Joerg Bruehe <joerg@mysql.com>

- Include the new man pages for "my_print_defaults" and "mysql_tzinfo_to_sql"
  in the server RPM.
- The "mysqlmanager" man page got moved from section 1 to 8.

* Thu Nov 30 2006 Joerg Bruehe <joerg@mysql.com>

- Call "make install" using "benchdir_root=%{_datadir}",
  because that is affecting the regression test suite as well.

* Thu Nov 16 2006 Joerg Bruehe <joerg@mysql.com>

- Explicitly note that the "MySQL-shared" RPMs (as built by MySQL AB)
  replace "mysql-shared" (as distributed by SuSE) to allow easy upgrading
  (bug#22081).

* Mon Nov 13 2006 Joerg Bruehe <joerg@mysql.com>

- Add "--with-partition" to all server builds.

- Use "--report-features" in one test run per server build.

* Tue Aug 15 2006 Joerg Bruehe <joerg@mysql.com>

- The "max" server is removed from packages, effective from 5.1.12-beta.
  Delete all steps to build, package, or install it.

* Mon Jul 10 2006 Joerg Bruehe <joerg@mysql.com>

- Fix a typing error in the "make" target for the Perl script to run the tests.

* Tue Jul 04 2006 Joerg Bruehe <joerg@mysql.com>

- Use the Perl script to run the tests, because it will automatically check
  whether the server is configured with SSL.

* Tue Jun 27 2006 Joerg Bruehe <joerg@mysql.com>

- move "mysqldumpslow" from the client RPM to the server RPM (bug#20216)

- Revert all previous attempts to call "mysql_upgrade" during RPM upgrade,
  there are some more aspects which need to be solved before this is possible.
  For now, just ensure the binary "mysql_upgrade" is delivered and installed.

* Thu Jun 22 2006 Joerg Bruehe <joerg@mysql.com>

- Close a gap of the previous version by explicitly using
  a newly created temporary directory for the socket to be used
  in the "mysql_upgrade" operation, overriding any local setting.

* Tue Jun 20 2006 Joerg Bruehe <joerg@mysql.com>

- To run "mysql_upgrade", we need a running server;
  start it in isolation and skip password checks.

* Sat May 20 2006 Kent Boortz <kent@mysql.com>

- Always compile for PIC, position independent code.

* Wed May 10 2006 Kent Boortz <kent@mysql.com>

- Use character set "all" when compiling with Cluster, to make Cluster
  nodes independent on the character set directory, and the problem
  that two RPM sub packages both wants to install this directory.

* Mon May 01 2006 Kent Boortz <kent@mysql.com>

- Use "./libtool --mode=execute" instead of searching for the
  executable in current directory and ".libs".

* Fri Apr 28 2006 Kent Boortz <kent@mysql.com>

- Install and run "mysql_upgrade"

* Wed Apr 12 2006 Jim Winstead <jimw@mysql.com>

- Remove sql-bench, and MySQL-bench RPM (will be built as an independent
  project from the mysql-bench repository)

* Tue Apr 11 2006 Jim Winstead <jimw@mysql.com>

- Remove old mysqltestmanager and related programs
* Sat Apr 01 2006 Kent Boortz <kent@mysql.com>

- Set $LDFLAGS from $MYSQL_BUILD_LDFLAGS

* Tue Mar 07 2006 Kent Boortz <kent@mysql.com>

- Changed product name from "Community Edition" to "Community Server"

* Mon Mar 06 2006 Kent Boortz <kent@mysql.com>

- Fast mutexes is now disabled by default, but should be
  used in Linux builds.

* Mon Feb 20 2006 Kent Boortz <kent@mysql.com>

- Reintroduced a max build
- Limited testing of 'debug' and 'max' servers
- Berkeley DB only in 'max'

* Mon Feb 13 2006 Joerg Bruehe <joerg@mysql.com>

- Use "-i" on "make test-force";
  this is essential for later evaluation of this log file.

* Thu Feb 09 2006 Kent Boortz <kent@mysql.com>

- Pass '-static' to libtool, link static with our own libraries, dynamic
  with system libraries.  Link with the bundled zlib.

* Wed Feb 08 2006 Kristian Nielsen <knielsen@mysql.com>

- Modified RPM spec to match new 5.1 debug+max combined community packaging.

* Sun Dec 18 2005 Kent Boortz <kent@mysql.com>

- Added "client/mysqlslap"

* Mon Dec 12 2005 Rodrigo Novo <rodrigo@mysql.com>

- Added zlib to the list of (static) libraries installed
- Added check against libtool wierdness (WRT: sql/mysqld || sql/.libs/mysqld)
- Compile MySQL with bundled zlib
- Fixed %packager name to "MySQL Production Engineering Team"

* Mon Dec 05 2005 Joerg Bruehe <joerg@mysql.com>

- Avoid using the "bundled" zlib on "shared" builds:
  As it is not installed (on the build system), this gives dependency
  problems with "libtool" causing the build to fail.
  (Change was done on Nov 11, but left uncommented.)

* Tue Nov 22 2005 Joerg Bruehe <joerg@mysql.com>

- Extend the file existence check for "init.d/mysql" on un-install
  to also guard the call to "insserv"/"chkconfig".

* Thu Oct 27 2005 Lenz Grimmer <lenz@grimmer.com>

- added more man pages

* Wed Oct 19 2005 Kent Boortz <kent@mysql.com>

- Made yaSSL support an option (off by default)

* Wed Oct 19 2005 Kent Boortz <kent@mysql.com>

- Enabled yaSSL support

* Sat Oct 15 2005 Kent Boortz <kent@mysql.com>

- Give mode arguments the same way in all places
- Moved copy of mysqld.a to "standard" build, but
  disabled it as we don't do embedded yet in 5.0

* Fri Oct 14 2005 Kent Boortz <kent@mysql.com>

- For 5.x, always compile with --with-big-tables
- Copy the config.log file to location outside
  the build tree

* Fri Oct 14 2005 Kent Boortz <kent@mysql.com>

- Removed unneeded/obsolete configure options
- Added archive engine to standard server
- Removed the embedded server from experimental server
- Changed suffix "-Max" => "-max"
- Changed comment string "Max" => "Experimental"

* Thu Oct 13 2005 Lenz Grimmer <lenz@mysql.com>

- added a usermod call to assign a potential existing mysql user to the
  correct user group (BUG#12823)
- Save the perror binary built during Max build so it supports the NDB
  error codes (BUG#13740)
- added a separate macro "mysqld_group" to be able to define the
  user group of the mysql user seperately, if desired.

* Thu Sep 29 2005 Lenz Grimmer <lenz@mysql.com>

- fixed the removing of the RPM_BUILD_ROOT in the %clean section (the
  $RBR variable did not get expanded, thus leaving old build roots behind)

* Thu Aug 04 2005 Lenz Grimmer <lenz@mysql.com>

- Fixed the creation of the mysql user group account in the postinstall
  section (BUG 12348)
- Fixed enabling the Archive storage engine in the Max binary

* Tue Aug 02 2005 Lenz Grimmer <lenz@mysql.com>

- Fixed the Requires: tag for the server RPM (BUG 12233)

* Fri Jul 15 2005 Lenz Grimmer <lenz@mysql.com>

- create a "mysql" user group and assign the mysql user account to that group
  in the server postinstall section. (BUG 10984)

* Tue Jun 14 2005 Lenz Grimmer <lenz@mysql.com>

- Do not build statically on i386 by default, only when adding either "--with
  static" or "--define '_with_static 1'" to the RPM build options. Static
  linking really only makes sense when linking against the specially patched
  glibc 2.2.5.

* Mon Jun 06 2005 Lenz Grimmer <lenz@mysql.com>

- added mysql_client_test to the "bench" subpackage (BUG 10676)
- added the libndbclient static and shared libraries (BUG 10676)

* Wed Jun 01 2005 Lenz Grimmer <lenz@mysql.com>

- use "mysqldatadir" variable instead of hard-coding the path multiple times
- use the "mysqld_user" variable on all occasions a user name is referenced
- removed (incomplete) Brazilian translations
- removed redundant release tags from the subpackage descriptions

* Wed May 25 2005 Joerg Bruehe <joerg@mysql.com>

- Added a "make clean" between separate calls to "BuildMySQL".

* Thu May 12 2005 Guilhem Bichot <guilhem@mysql.com>

- Removed the mysql_tableinfo script made obsolete by the information schema

* Wed Apr 20 2005 Lenz Grimmer <lenz@mysql.com>

- Enabled the "blackhole" storage engine for the Max RPM

* Wed Apr 13 2005 Lenz Grimmer <lenz@mysql.com>

- removed the MySQL manual files (html/ps/texi) - they have been removed
  from the MySQL sources and are now available seperately.

* Mon Apr 4 2005 Petr Chardin <petr@mysql.com>

- old mysqlmanager, mysqlmanagerc and mysqlmanager-pwger renamed into
  mysqltestmanager, mysqltestmanager and mysqltestmanager-pwgen respectively

* Fri Mar 18 2005 Lenz Grimmer <lenz@mysql.com>

- Disabled RAID in the Max binaries once and for all (it has finally been
  removed from the source tree)

* Sun Feb 20 2005 Petr Chardin <petr@mysql.com>

- Install MySQL Instance Manager together with mysqld, touch mysqlmanager
  password file

* Mon Feb 14 2005 Lenz Grimmer <lenz@mysql.com>

- Fixed the compilation comments and moved them into the separate build sections
  for Max and Standard

* Mon Feb 7 2005 Tomas Ulin <tomas@mysql.com>

- enabled the "Ndbcluster" storage engine for the max binary
- added extra make install in ndb subdir after Max build to get ndb binaries
- added packages for ndbcluster storage engine

* Fri Jan 14 2005 Lenz Grimmer <lenz@mysql.com>

- replaced obsoleted "BuildPrereq" with "BuildRequires" instead

* Thu Jan 13 2005 Lenz Grimmer <lenz@mysql.com>

- enabled the "Federated" storage engine for the max binary

* Tue Jan 04 2005 Petr Chardin <petr@mysql.com>

- ISAM and merge storage engines were purged. As well as appropriate
  tools and manpages (isamchk and isamlog)

* Fri Dec 31 2004 Lenz Grimmer <lenz@mysql.com>

- enabled the "Archive" storage engine for the max binary
- enabled the "CSV" storage engine for the max binary
- enabled the "Example" storage engine for the max binary

* Thu Aug 26 2004 Lenz Grimmer <lenz@mysql.com>

- MySQL-Max now requires MySQL-server instead of MySQL (BUG 3860)

* Fri Aug 20 2004 Lenz Grimmer <lenz@mysql.com>

- do not link statically on IA64/AMD64 as these systems do not have
  a patched glibc installed

* Tue Aug 10 2004 Lenz Grimmer <lenz@mysql.com>

- Added libmygcc.a to the devel subpackage (required to link applications
  against the the embedded server libmysqld.a) (BUG 4921)

* Mon Aug 09 2004 Lenz Grimmer <lenz@mysql.com>

- Added EXCEPTIONS-CLIENT to the "devel" package

* Thu Jul 29 2004 Lenz Grimmer <lenz@mysql.com>

- disabled OpenSSL in the Max binaries again (the RPM packages were the
  only exception to this anyway) (BUG 1043)

* Wed Jun 30 2004 Lenz Grimmer <lenz@mysql.com>

- fixed server postinstall (mysql_install_db was called with the wrong
  parameter)

* Thu Jun 24 2004 Lenz Grimmer <lenz@mysql.com>

- added mysql_tzinfo_to_sql to the server subpackage
- run "make clean" instead of "make distclean"

* Mon Apr 05 2004 Lenz Grimmer <lenz@mysql.com>

- added ncurses-devel to the build prerequisites (BUG 3377)

* Thu Feb 12 2004 Lenz Grimmer <lenz@mysql.com>

- when using gcc, _always_ use CXX=gcc
- replaced Copyright with License field (Copyright is obsolete)

* Tue Feb 03 2004 Lenz Grimmer <lenz@mysql.com>

- added myisam_ftdump to the Server package

* Tue Jan 13 2004 Lenz Grimmer <lenz@mysql.com>

- link the mysql client against libreadline instead of libedit (BUG 2289)

* Mon Dec 22 2003 Lenz Grimmer <lenz@mysql.com>

- marked /etc/logrotate.d/mysql as a config file (BUG 2156)

* Sat Dec 13 2003 Lenz Grimmer <lenz@mysql.com>

- fixed file permissions (BUG 1672)

* Thu Dec 11 2003 Lenz Grimmer <lenz@mysql.com>

- made testing for gcc3 a bit more robust

* Fri Dec 05 2003 Lenz Grimmer <lenz@mysql.com>

- added missing file mysql_create_system_tables to the server subpackage

* Fri Nov 21 2003 Lenz Grimmer <lenz@mysql.com>

- removed dependency on MySQL-client from the MySQL-devel subpackage
  as it is not really required. (BUG 1610)

* Fri Aug 29 2003 Lenz Grimmer <lenz@mysql.com>

- Fixed BUG 1162 (removed macro names from the changelog)
- Really fixed BUG 998 (disable the checking for installed but
  unpackaged files)

* Tue Aug 05 2003 Lenz Grimmer <lenz@mysql.com>

- Fixed BUG 959 (libmysqld not being compiled properly)
- Fixed BUG 998 (RPM build errors): added missing files to the
  distribution (mysql_fix_extensions, mysql_tableinfo, mysqldumpslow,
  mysql_fix_privilege_tables.1), removed "-n" from install section.

* Wed Jul 09 2003 Lenz Grimmer <lenz@mysql.com>

- removed the GIF Icon (file was not included in the sources anyway)
- removed unused variable shared_lib_version
- do not run automake before building the standard binary
  (should not be necessary)
- add server suffix '-standard' to standard binary (to be in line
  with the binary tarball distributions)
- Use more RPM macros (_exec_prefix, _sbindir, _libdir, _sysconfdir,
  _datadir, _includedir) throughout the spec file.
- allow overriding CC and CXX (required when building with other compilers)

* Fri May 16 2003 Lenz Grimmer <lenz@mysql.com>

- re-enabled RAID again

* Wed Apr 30 2003 Lenz Grimmer <lenz@mysql.com>

- disabled MyISAM RAID (--with-raid) - it throws an assertion which
  needs to be investigated first.

* Mon Mar 10 2003 Lenz Grimmer <lenz@mysql.com>

- added missing file mysql_secure_installation to server subpackage
  (BUG 141)

* Tue Feb 11 2003 Lenz Grimmer <lenz@mysql.com>

- re-added missing pre- and post(un)install scripts to server subpackage
- added config file /etc/my.cnf to the file list (just for completeness)
- make sure to create the datadir with 755 permissions

* Mon Jan 27 2003 Lenz Grimmer <lenz@mysql.com>

- removed unused CC and CXX variables
- CFLAGS and CXXFLAGS should honor RPM_OPT_FLAGS

* Fri Jan 24 2003 Lenz Grimmer <lenz@mysql.com>

- renamed package "MySQL" to "MySQL-server"
- fixed Copyright tag
- added mysql_waitpid to client subpackage (required for mysql-test-run)

* Wed Nov 27 2002 Lenz Grimmer <lenz@mysql.com>

- moved init script from /etc/rc.d/init.d to /etc/init.d (the majority of
  Linux distributions now support this scheme as proposed by the LSB either
  directly or via a compatibility symlink)
- Use new "restart" init script action instead of starting and stopping
  separately
- Be more flexible in activating the automatic bootup - use insserv (on
  older SuSE versions) or chkconfig (Red Hat, newer SuSE versions and
  others) to create the respective symlinks

* Wed Sep 25 2002 Lenz Grimmer <lenz@mysql.com>

- MySQL-Max now requires MySQL >= 4.0 to avoid version mismatches
  (mixing 3.23 and 4.0 packages)

* Fri Aug 09 2002 Lenz Grimmer <lenz@mysql.com>

- Turn off OpenSSL in MySQL-Max for now until it works properly again
- enable RAID for the Max binary instead
- added compatibility link: safe_mysqld -> mysqld_safe to ease the
  transition from 3.23

* Thu Jul 18 2002 Lenz Grimmer <lenz@mysql.com>

- Reworked the build steps a little bit: the Max binary is supposed
  to include OpenSSL, which cannot be linked statically, thus trying
  to statically link against a special glibc is futile anyway
- because of this, it is not required to make yet another build run
  just to compile the shared libs (saves a lot of time)
- updated package description of the Max subpackage
- clean up the BuildRoot directory afterwards

* Mon Jul 15 2002 Lenz Grimmer <lenz@mysql.com>

- Updated Packager information
- Fixed the build options: the regular package is supposed to
  include InnoDB and linked statically, while the Max package
  should include BDB and SSL support

* Fri May 03 2002 Lenz Grimmer <lenz@mysql.com>

- Use more RPM macros (e.g. infodir, mandir) to make the spec
  file more portable
- reorganized the installation of documentation files: let RPM
  take care of this
- reorganized the file list: actually install man pages along
  with the binaries of the respective subpackage
- do not include libmysqld.a in the devel subpackage as well, if we
  have a special "embedded" subpackage
- reworked the package descriptions

* Mon Oct  8 2001 Monty

- Added embedded server as a separate RPM

* Fri Apr 13 2001 Monty

- Added mysqld-max to the distribution

* Tue Jan 2  2001  Monty

- Added mysql-test to the bench package

* Fri Aug 18 2000 Tim Smith <tim@mysql.com>

- Added separate libmysql_r directory; now both a threaded
  and non-threaded library is shipped.

* Tue Sep 28 1999 David Axmark <davida@mysql.com>

- Added the support-files/my-example.cnf to the docs directory.

- Removed devel dependency on base since it is about client
  development.

* Wed Sep 8 1999 David Axmark <davida@mysql.com>

- Cleaned up some for 3.23.

* Thu Jul 1 1999 David Axmark <davida@mysql.com>

- Added support for shared libraries in a separate sub
  package. Original fix by David Fox (dsfox@cogsci.ucsd.edu)

- The --enable-assembler switch is now automatically disables on
  platforms there assembler code is unavailable. This should allow
  building this RPM on non i386 systems.

* Mon Feb 22 1999 David Axmark <david@detron.se>

- Removed unportable cc switches from the spec file. The defaults can
  now be overridden with environment variables. This feature is used
  to compile the official RPM with optimal (but compiler version
  specific) switches.

- Removed the repetitive description parts for the sub rpms. Maybe add
  again if RPM gets a multiline macro capability.

- Added support for a pt_BR translation. Translation contributed by
  Jorge Godoy <jorge@bestway.com.br>.

* Wed Nov 4 1998 David Axmark <david@detron.se>

- A lot of changes in all the rpm and install scripts. This may even
  be a working RPM :-)

* Sun Aug 16 1998 David Axmark <david@detron.se>

- A developers changelog for MySQL is available in the source RPM. And
  there is a history of major user visible changed in the Reference
  Manual.  Only RPM specific changes will be documented here.
