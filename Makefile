PYTHON          ?= python
CC_QNX_AARCH64  ?= qcc -Vgcc_ntoaarch64le
CC_QNX_X86_64   ?= qcc -Vgcc_ntox86_64
CFLAGS           = -std=c11 -O2 -Wall -Wextra -Iport

.PHONY: all test audit qnx-aarch64 qnx-x86_64

all: test

test:
	$(PYTHON) -m unittest discover -s tests -v

audit:
	$(PYTHON) src/port_auditor.py --out data/qnx8_port_audit.json

qnx-aarch64:
	mkdir -p build
	$(CC_QNX_AARCH64) -D__QNXNTO__ -D_QNX_SOURCE $(CFLAGS) port/qnx8_port_shim.c -o build/qnx8_port_shim_aarch64
	bash scripts/build_qnx8_port.sh aarch64le

qnx-x86_64:
	mkdir -p build
	$(CC_QNX_X86_64) -D__QNXNTO__ -D_QNX_SOURCE $(CFLAGS) port/qnx8_port_shim.c -o build/qnx8_port_shim_x86_64
	bash scripts/build_qnx8_port.sh x86_64
