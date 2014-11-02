#!/usr/bin/env python
# -*- coding: utf-8 -*-

# -----------------------------------------------------------------------------
# Title         : command.py
# Author        : Tushar Saxena (tushar.saxena@gmail.com)
# Date          : 12-Sep-2014
# Description   : Network stats monitor - generic command handler
# -----------------------------------------------------------------------------

# -------------------------------------
# Imports
# -------------------------------------
import subprocess
import sys
import traceback
import time

# -------------------------------------
class Command:
	# -------------------------------------
	command = None
	logger = None

	# -------------------------------------
	def __init__(self, command, logger):
		# -------------------------------------
		self.command = command
		self.logger = logger

	# -------------------------------------
	def execute(self):
		# -------------------------------------
		try:
			t_start = time.time()
			p = subprocess.Popen(self.command, shell=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
			lines = ''.join(p.communicate())
			stat = float(lines[:-1])
			execution_time = time.time() - t_start
			log_msg = 'Command = %s :: Execution Time = %s' % (self.command, execution_time)
			self.logger.logf(level=self.logger.DEBUG, module='command', operation='execute', msg=log_msg)
			return lines, stat, execution_time
		except Exception as _:
			exc_type, exc_value, exc_traceback = sys.exc_info()
			log_msg = 'Exception = %s :: Stacktrace = %s' % (traceback.format_exception_only(exc_type, exc_value)[0][:-1], traceback.extract_tb(exc_traceback))
			self.logger.logf(level=self.logger.ERROR, module='command', operation='execute', msg=log_msg)

# -------------------------------------
if __name__ == '__main__':
	# -------------------------------------
	print "Cannot execute this script as a standalone program"
