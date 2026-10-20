"""Static protocol-contract checks for the ESPHome component.

These tests read the C++ source; they do NOT compile or execute it and cannot
prove hardware behavior. They keep the documented ACK table, the name mapping,
and the known timeout overlap from drifting while the C++ test harness is not
available.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = ROOT / "esphome" / "components" / "tzm1026" / "tzm1026.h"
SOURCE = ROOT / "esphome" / "components" / "tzm1026" / "tzm1026.cpp"

EXPECTED_ACKS = {
    "ACK_SUCCESS": 0x00,
    "ACK_FAIL": 0x01,
    "ACK_FULL": 0x04,
    "ACK_NOUSER": 0x05,
    "ACK_USER_EXIST": 0x07,
    "ACK_TIMEOUT": 0x08,
    "ACK_HARDWAREERROR": 0x0A,
    "ACK_IMAGEERROR": 0x10,
    "ACK_ALGORITHMFAIL": 0x11,
    "ACK_HOMOLOGYFAIL": 0x12,
    "ACK_BREAK": 0x18,
}

EXPECTED_NAMES = {
    "ACK_SUCCESS": "SUCCESS",
    "ACK_FAIL": "FAIL",
    "ACK_FULL": "FULL",
    "ACK_NOUSER": "NOUSER",
    "ACK_USER_EXIST": "USER_EXIST",
    "ACK_TIMEOUT": "TIMEOUT",
    "ACK_HARDWAREERROR": "HARDWARE_ERROR",
    "ACK_IMAGEERROR": "IMAGE_ERROR",
    "ACK_ALGORITHMFAIL": "ALGORITHM_FAIL",
    "ACK_HOMOLOGYFAIL": "HOMOLOGY_FAIL",
    "ACK_BREAK": "BREAK",
}


class AckContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.header = HEADER.read_text(encoding="utf-8")
        cls.source = SOURCE.read_text(encoding="utf-8")
        enum_match = re.search(r"enum Ack\s*:\s*uint8_t\s*\{(?P<body>.*?)\};", cls.header, re.S)
        if enum_match is None:
            raise AssertionError("Ack enum not found in tzm1026.h")
        cls.enum_pairs = re.findall(r"\b(ACK_[A-Z_]+)\s*=\s*0x([0-9A-Fa-f]+)", enum_match.group("body"))

    def test_ack_names_and_values(self):
        self.assertEqual([name for name, _ in self.enum_pairs], list(EXPECTED_ACKS))
        self.assertEqual({name: int(value, 16) for name, value in self.enum_pairs}, EXPECTED_ACKS)

    def test_ack_name_mapping(self):
        mapping = dict(re.findall(r'case\s+(ACK_[A-Z_]+)\s*:\s*return\s+"([A-Z_]+)"\s*;', self.source))
        self.assertEqual(mapping, EXPECTED_NAMES)
        self.assertIn('default: return "UNKNOWN";', self.source)

    def test_timeout_source_overlap_is_explicit(self):
        # ACK_TIMEOUT is used both for module image-collection timeouts and for
        # local operation/UART timeouts. Only the accompanying error text
        # distinguishes the source. Guard the documented limitation.
        self.assertIn('command_failed_(ACK_TIMEOUT, "OPERATION_TIMEOUT")', self.source)
        self.assertIn('command_failed_(ACK_TIMEOUT, "UART_TIMEOUT")', self.source)

    def test_match_zero_guard_is_explicit(self):
        # The manager still rejects finger_id 0. Keep the C++ match path's
        # non-zero guard visible to the static contract test.
        self.assertIn("if (response.user_id != 0)", self.source)


if __name__ == "__main__":
    unittest.main()
