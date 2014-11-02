#!/usr/bin/env python
# -*- coding: utf-8 -*-

# -----------------------------------------------------------------------------
# Title         : graphite-hw-stats.py
# Author        : Tushar Saxena (tushar.saxena@gmail.com)
# Date          : 01-Nov-2014
# Description   : Hardware stats monitor
# -----------------------------------------------------------------------------
# TODO: Exception handling
# TODO: Lock
# TODO: Comments
# TODO: Run pylint

# -------------------------------------
# Imports
# -------------------------------------
import json
import os
import statsd
import sys
import traceback
import uuid

from hardwarestats import HardwareStats
from logger import Logger
from optparse import OptionParser
from requests import session, codes
from threadpool import *

# -------------------------------------
# Globals
# -------------------------------------
APP_NAME = 'graphite-hw-stats'
UUID = uuid.uuid4()
NUM_THREADS = 5
DEFAULT_CONFIG_FILE = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'config', 'config.json')
IPIFY_URL = 'http://api.ipify.org'
# LOCK_TIMEOUT = 60
# LOCK_NAME = APP_NAME
# LOCK_DIR = 'locks'
# LOCK_TIMEOUT = 60

# -------------------------------------
def parse_options():
	# -------------------------------------

	usage = 'Usage: %prog [options]'
	parser = OptionParser(usage)

	parser.add_option('-l', '--cluster', action='store', dest='cluster', default=None, help='Cluster name to use for StatsD [default=%default]')
	parser.add_option('-o', '--host', action='store', dest='host', default=None, help='Host name to use for StatsD [default=%default]')
	parser.add_option('-c', '--config', action='store', dest='config', default=DEFAULT_CONFIG_FILE, help='Configuration file to use [default=%default]')
	parser.add_option('-v', '--verbose', action='store_true', dest='verbose', default=False, help='Show verbose output [default=%default]')
	parser.add_option('-d', '--debug', action='store_true', dest='debug', default=False, help='Show debugging output [default=%default]')
	# parser.add_option('-f', '--force', action='store_true', dest='force', default=False, help='Force processing (ignore lock file). Kills locked processes [default=%default]')

	(options, args) = parser.parse_args()

	if len(args):
		parser.print_help()
		sys.exit(1)

	if not options.cluster:
		print 'No cluster specified (-l or --cluster CLUSTER)'
		parser.print_help()
		sys.exit(1)

	if not options.host:
		print 'No host alias specified (-o or --host HOST)'
		parser.print_help()
		sys.exit(1)

	return options

# -------------------------------------
if __name__ == '__main__':
	# -------------------------------------
	# Parse command line args
	options = parse_options()

	"""
	# Lock handling
	lock = LockHelper(uuid=UUID, lock_dir=options.lock_dir, lock_name=options.lock_name, force=options.force, verbose=options.verbose, timeout=LOCK_TIMEOUT)

	try:
		# Acquire lock
		if lock.acquire():
			# Execute command
			lock.execute(options.command)
		else:
			# Exit with error code 1
			sys.exit(1)
	except Exception:
		# Exit with error code 2
		print traceback.format_exc()
		sys.exit(2)
	finally:
		# Release lock
		if lock.is_acquired():
			lock.release()
	"""

	# Initialize logger
	logger = Logger(name='graphite-hw-stats', debug=options.debug, verbose=options.verbose)

	# Load config file
	if os.path.exists(options.config):
		# Load config file
		with open(options.config) as json_data_file:
			config = json.load(json_data_file)
		log_msg = 'Loaded config file <%s>' % (options.config)
		logger.logf(level=logger.INFO, module='graphite-hw-stats', operation='config', msg=log_msg)
	else:
		log_msg = 'Config file <%s> does not exist. Exiting ...' % (options.config)
		logger.logf(level=logger.INFO, module='graphite-hw-stats', operation='config', msg=log_msg)
		sys.exit(1)

	# Get public IP address
	ip_address = 'unknown-ip'
	with session() as web_session:
		response = web_session.get(IPIFY_URL)
		if response.status_code == codes.ok:
			ip_address = response.text

	log_msg = 'Public IP address : %s' % (ip_address)
	logger.logf(level=logger.INFO, module='graphite-hw-stats', operation='public_ip_address', msg=log_msg)

	ip_address = ip_address.replace('.', '_')

	# Initialize objects
	threadpool = ThreadPool(NUM_THREADS)
	log_msg = 'Initializing threadpool with %d threads' % (NUM_THREADS)
	logger.logf(level=logger.INFO, module='graphite-hw-stats', operation='threadpool', msg=log_msg)
	statsd_connection = statsd.Connection(host=config['statsd']['host'], port=config['statsd']['port'], sample_rate=config['statsd']['sample_rate'])
	base_stat_bucket = config['statsd']['base_stat_bucket'].replace('CLUSTER', options.cluster).replace('HOST', options.host).replace('IPADDRESS', ip_address)
	statsd_client = statsd.Client(base_stat_bucket, statsd_connection)
	hardware_stats = HardwareStats(logger)

	try:
		# Enqueue execution methods in threadpool
		for stats_config_entry in config['stats']:
			command = stats_config_entry['command']
			statsd_tag = stats_config_entry['statsd_tag']
			threadpool.enqueue(hardware_stats.execute, statsd_client, statsd_tag, command)
			log_msg = 'Queuing request with parameters statsd_tag=%s command=%s' % (statsd_tag, command)
			logger.logf(level=logger.DEBUG, module='graphite-hw-stats', operation='execute', msg=log_msg)
		# Wait for threads to complete
		threadpool.wait()

	except Exception as _:
		exc_type, exc_value, exc_traceback = sys.exc_info()
		log_msg = 'Exception = %s :: Stacktrace = %s' % (traceback.format_exception_only(exc_type, exc_value)[0][:-1], traceback.extract_tb(exc_traceback))
		logger.logf(level=logger.ERROR, module='graphite-hw-stats', operation='execute', msg=log_msg)

	# Exit
	sys.exit(0)
