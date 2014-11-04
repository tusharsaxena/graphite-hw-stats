#!/usr/bin/env python
# -*- coding: utf-8 -*-

# -----------------------------------------------------------------------------
# Title         : hardwarestats.py
# Author        : Tushar Saxena (tushar.saxena@gmail.com)
# Date          : 01-Nov-2014
# Description   : Hardware stats monitor
# -----------------------------------------------------------------------------

# -------------------------------------
# Imports
# -------------------------------------
import statsd
import sys
import traceback

from command import Command

# -------------------------------------
# Globals
# -------------------------------------

# -------------------------------------
class HardwareStats:
	# -------------------------------------
	logger = None

	# -------------------------------------
	def __init__(self, logger):
		# -------------------------------------
		self.logger = logger
		self.cc = Command(logger=self.logger)

	# -------------------------------------
	def execute(self, statsd_client=None, statsd_tag=None, command=None):
		# -------------------------------------
		try:
			# Execute command
			
			lines, stat, execution_time = self.cc.execute(command=command)
			log_msg = '%s | Stat = %s :: Execution Time = %s' % (statsd_tag, stat, execution_time)
			self.logger.logf(verbose=True, level=self.logger.INFO, module='hardwarestats', operation='execute', msg=log_msg)
			log_msg = '%s | Lines = %s' % (statsd_tag, lines.split('\n'))
			self.logger.logf(level=self.logger.DEBUG, module='hardwarestats', operation='execute_lines', msg=log_msg)

			# Send stats via StatsD
			self.__send_statsd(statsd_client, statsd_tag, stat)
		except Exception as _:
			exc_type, exc_value, exc_traceback = sys.exc_info()
			log_msg = 'Exception = %s :: Stacktrace = %s' % (traceback.format_exception_only(exc_type, exc_value)[0][:-1], traceback.extract_tb(exc_traceback))
			self.logger.logf(level=self.logger.ERROR, module='hardwarestats', operation='execute', msg=log_msg)

	# -------------------------------------
	def __send_statsd(self, client, statsd_tag, stat):
		# -------------------------------------
		try:
			if client is None:
				return
			gauge = client.get_client(class_=statsd.Gauge)
			gauge.send(statsd_tag, stat)
			log_msg = '%s | Stat = %s' % (statsd_tag, stat)
			self.logger.logf(level=self.logger.DEBUG, module='hardwarestats', operation='statsd', msg=log_msg)
		except Exception as _:
			exc_type, exc_value, exc_traceback = sys.exc_info()
			log_msg = 'Exception = %s :: Stacktrace = %s' % (traceback.format_exception_only(exc_type, exc_value)[0][:-1], traceback.extract_tb(exc_traceback))
			self.logger.logf(level=self.logger.ERROR, module='hardwarestats', operation='execute', msg=log_msg)

# -------------------------------------
if __name__ == '__main__':
	# -------------------------------------
	print "Cannot execute this script as a standalone program"
