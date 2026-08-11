"""Tests for AS3 remote-log pool member construction and DNS profile inclusion."""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock

from backend.as3_log_profiles import (
    DEFAULT_DNS_LOG_NAME,
    _dns_logging_profile,
    _pool_member,
    build_log_profiles_declaration,
)
from backend.log_forwarding import LOG_PUBLISHER_NAME


class PoolMemberTests(unittest.TestCase):
    def test_ip_member_uses_static_server_addresses(self) -> None:
        member = _pool_member("10.1.1.50", 5141)
        self.assertEqual(member["addressDiscovery"], "static")
        self.assertEqual(member["serverAddresses"], ["10.1.1.50"])
        self.assertEqual(member["servicePort"], 5141)
        self.assertTrue(member["shareNodes"])
        self.assertNotIn("hostname", member)

    def test_hostname_member_uses_fqdn_discovery(self) -> None:
        member = _pool_member("logs.example.com", 5140)
        self.assertEqual(member["addressDiscovery"], "fqdn")
        self.assertEqual(member["hostname"], "logs.example.com")
        self.assertEqual(member["servicePort"], 5140)
        self.assertTrue(member["autoPopulate"])
        self.assertTrue(member["shareNodes"])
        self.assertNotIn("serverAddresses", member)


class DnsLoggingProfileTests(unittest.TestCase):
    def test_dns_logging_profile_uses_shared_publisher(self) -> None:
        profile = _dns_logging_profile()
        self.assertEqual(profile["class"], "DNS_Logging_Profile")
        self.assertTrue(profile["logQueriesEnabled"])
        self.assertTrue(profile["logResponsesEnabled"])
        self.assertEqual(profile["logPublisher"], {"use": LOG_PUBLISHER_NAME})

    def test_declaration_includes_dns_profile_and_syslog_chain(self) -> None:
        client = MagicMock()
        client.get.return_value.json.return_value = {"version": "3.50.0"}
        declaration = build_log_profiles_declaration(
            client,
            log_host="10.1.1.50",
            include_ltm=False,
            include_asm=False,
            include_afm=False,
            include_dns=True,
        )
        app = declaration["Common"]["Shared"]
        self.assertIn(DEFAULT_DNS_LOG_NAME, app)
        self.assertEqual(app[DEFAULT_DNS_LOG_NAME]["class"], "DNS_Logging_Profile")
        self.assertIn(LOG_PUBLISHER_NAME, app)


if __name__ == "__main__":
    unittest.main()
