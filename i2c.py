#!/usr/bin/env python3
"""
I2C wrapper matching robot_hat I2C line-for-line.
Auto-installs smbus2 from bundled wheel if missing.
"""

import logging
import subprocess
import time
import os
import sys

try:
    from smbus2 import SMBus
except ImportError:
    print("smbus2 not found, installing from bundled wheel...")
    _whl = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smbus2-0.6.0-py2.py3-none-any.whl")
    _cmd = [sys.executable, "-m", "pip", "install", _whl if os.path.exists(_whl) else "smbus2", "-q"]
    try:
        subprocess.check_call(_cmd)
    except subprocess.CalledProcessError:
        subprocess.check_call(_cmd + ["--break-system-packages"])
    from smbus2 import SMBus


# --- _Basic_class (inlined from robot_hat.basic) ---

class _Basic_class(object):
    _class_name = '_Basic_class'
    DEBUG_LEVELS = {
        'debug': logging.DEBUG,
        'info': logging.INFO,
        'warning': logging.WARNING,
        'error': logging.ERROR,
        'critical': logging.CRITICAL,
    }
    DEBUG_NAMES = ['critical', 'error', 'warning', 'info', 'debug']

    def __init__(self, debug_level='warning'):
        self.logger = logging.getLogger(f"self._class_name-{time.time()}")
        self.ch = logging.StreamHandler()
        form = "%(asctime)s\t[%(levelname)s]\t%(message)s"
        self.formatter = logging.Formatter(form)
        self.ch.setFormatter(self.formatter)
        self.logger.addHandler(self.ch)
        self._debug = self.logger.debug
        self._info = self.logger.info
        self._warning = self.logger.warning
        self._error = self.logger.error
        self._critical = self.logger.critical
        self.debug_level = debug_level

    @property
    def debug_level(self):
        return self._debug_level

    @debug_level.setter
    def debug_level(self, debug):
        if debug in range(5):
            self._debug_level = self.DEBUG_NAMES[debug]
        elif debug in self.DEBUG_NAMES:
            self._debug_level = debug
        else:
            raise ValueError(
                f'Debug value must be 0(critical), 1(error), 2(warning), 3(info) or 4(debug), not "{debug}".')
        self.logger.setLevel(self.DEBUG_LEVELS[self._debug_level])
        self.ch.setLevel(self.DEBUG_LEVELS[self._debug_level])
        self._debug(f'Set logging level to [{self._debug_level}]')


# --- run_command (inlined from robot_hat.utils) ---

def run_command(cmd):
    p = subprocess.Popen(
        cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    result = p.stdout.read().decode('utf-8')
    status = p.poll()
    return status, result


# --- retry wrapper (from original i2c.py) ---

def _retry_wrapper(func):
    def wrapper(self, *arg, **kwargs):
        for _ in range(self.RETRY):
            try:
                return func(self, *arg, **kwargs)
            except OSError:
                self._debug(f"OSError: {func.__name__}")
                continue
        else:
            return False
    return wrapper


# --- I2C class (from original i2c.py, unchanged logic) ---

class I2C(_Basic_class):

    RETRY = 5

    def __init__(self, address=None, bus=1, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._bus = bus
        self._smbus = SMBus(self._bus)
        if isinstance(address, list):
            connected_devices = self.scan()
            for _addr in address:
                if _addr in connected_devices:
                    self.address = _addr
                    break
            else:
                self.address = address[0]
        else:
            self.address = address

    @_retry_wrapper
    def _write_byte(self, data):
        self._debug(f"_write_byte: [0x{data:02X}]")
        result = self._smbus.write_byte(self.address, data)
        return result

    @_retry_wrapper
    def _write_byte_data(self, reg, data):
        self._debug(f"_write_byte_data: [0x{reg:02X}] [0x{data:02X}]")
        return self._smbus.write_byte_data(self.address, reg, data)

    @_retry_wrapper
    def _write_word_data(self, reg, data):
        self._debug(f"_write_word_data: [0x{reg:02X}] [0x{data:04X}]")
        return self._smbus.write_word_data(self.address, reg, data)

    @_retry_wrapper
    def _write_i2c_block_data(self, reg, data):
        self._debug(
            f"_write_i2c_block_data: [0x{reg:02X}] {[f'0x{i:02X}' for i in data]}"
        )
        return self._smbus.write_i2c_block_data(self.address, reg, data)

    @_retry_wrapper
    def _read_byte(self):
        result = self._smbus.read_byte(self.address)
        self._debug(f"_read_byte: [0x{result:02X}]")
        return result

    @_retry_wrapper
    def _read_byte_data(self, reg):
        result = self._smbus.read_byte_data(self.address, reg)
        self._debug(f"_read_byte_data: [0x{reg:02X}] [0x{result:02X}]")
        return result

    @_retry_wrapper
    def _read_word_data(self, reg):
        result = self._smbus.read_word_data(self.address, reg)
        result_list = [result & 0xFF, (result >> 8) & 0xFF]
        self._debug(f"_read_word_data: [0x{reg:02X}] [0x{result:04X}]")
        return result_list

    @_retry_wrapper
    def _read_i2c_block_data(self, reg, num):
        result = self._smbus.read_i2c_block_data(self.address, reg, num)
        self._debug(
            f"_read_i2c_block_data: [0x{reg:02X}] {[f'0x{i:02X}' for i in result]}"
        )
        return result

    def scan(self):
        cmd = f"i2cdetect -y {self._bus}"
        _, output = run_command(cmd)
        outputs = output.split('\n')[1:]
        addresses = []
        for tmp_addresses in outputs:
            if tmp_addresses == "":
                continue
            tmp_addresses = tmp_addresses.split(':')[1]
            tmp_addresses = tmp_addresses.strip().split(' ')
            for address in tmp_addresses:
                if address != '--':
                    addresses.append(int(address, 16))
        return addresses

    def write(self, data):
        if isinstance(data, bytearray):
            data_all = list(data)
        elif isinstance(data, int):
            if data == 0:
                data_all = [0]
            else:
                data_all = []
                while data > 0:
                    data_all.append(data & 0xFF)
                    data >>= 8
        elif isinstance(data, list):
            data_all = data
        else:
            raise ValueError(
                f"write data must be int, list, or bytearray, not {type(data)}"
            )

        if len(data_all) == 1:
            data = data_all[0]
            self._write_byte(data)
        elif len(data_all) == 2:
            reg = data_all[0]
            data = data_all[1]
            self._write_byte_data(reg, data)
        elif len(data_all) == 3:
            reg = data_all[0]
            data = (data_all[2] << 8) + data_all[1]
            self._write_word_data(reg, data)
        else:
            reg = data_all[0]
            data = list(data_all[1:])
            self._write_i2c_block_data(reg, data)

    def read(self, length=1):
        if not isinstance(length, int):
            raise ValueError(f"length must be int, not {type(length)}")
        result = []
        for _ in range(length):
            result.append(self._read_byte())
        return result

    def __del__(self):
        self._smbus.close()
        self._smbus = None
