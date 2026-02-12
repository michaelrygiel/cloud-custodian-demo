# Copyright The Cloud Custodian Authors.
# SPDX-License-Identifier: Apache-2.0

from .common import BaseTest


class TestLogGroupRetentionSizeFilters(BaseTest):

    def test_stored_bytes_filter(self):
        factory = self.replay_flight_data("test_log_group_filter_stored_bytes")
        p = self.load_policy(
            {
                "name": "log-group-large-stored-bytes",
                "resource": "aws.log-group",
                "filters": [
                    {
                        "type": "value",
                        "key": "StoredBytes",
                        "value": 104857600,
                        "op": "greater-than",
                    }
                ],
            },
            session_factory=factory,
        )
        resources = p.run()
        self.assertEqual(len(resources), 1)
        self.assertEqual(resources[0]["logGroupName"], "/aws/lambda/high-volume")
        self.assertEqual(resources[0]["StoredBytes"], 209715200)
        self.assertEqual(resources[0]["storedBytes"], 209715200)

    def test_stored_bytes_zero_filter(self):
        factory = self.replay_flight_data("test_log_group_filter_stored_bytes")
        p = self.load_policy(
            {
                "name": "log-group-zero-stored-bytes",
                "resource": "aws.log-group",
                "filters": [
                    {
                        "type": "value",
                        "key": "storedBytes",
                        "value": 0,
                        "op": "equal",
                    }
                ],
            },
            session_factory=factory,
        )
        resources = p.run()
        self.assertEqual(len(resources), 1)
        self.assertEqual(resources[0]["logGroupName"], "/aws/lambda/empty-group")

    def test_retention_absent_filter(self):
        factory = self.replay_flight_data("test_log_group_filter_retention_absent")
        p = self.load_policy(
            {
                "name": "log-group-no-retention",
                "resource": "aws.log-group",
                "filters": [
                    {
                        "type": "value",
                        "key": "RetentionInDays",
                        "value": "absent",
                    }
                ],
            },
            session_factory=factory,
        )
        resources = p.run()
        self.assertEqual(len(resources), 1)
        self.assertEqual(resources[0]["logGroupName"], "/aws/lambda/no-retention")
        self.assertNotIn("retentionInDays", resources[0])
        self.assertNotIn("RetentionInDays", resources[0])

    def test_retention_present_filter(self):
        factory = self.replay_flight_data("test_log_group_filter_retention_present")
        p = self.load_policy(
            {
                "name": "log-group-has-retention",
                "resource": "aws.log-group",
                "filters": [
                    {
                        "type": "value",
                        "key": "RetentionInDays",
                        "value": "present",
                    }
                ],
            },
            session_factory=factory,
        )
        resources = p.run()
        self.assertEqual(len(resources), 1)
        self.assertEqual(resources[0]["logGroupName"], "/aws/lambda/has-retention")
        self.assertEqual(resources[0]["RetentionInDays"], 90)
        self.assertEqual(resources[0]["retentionInDays"], 90)

    def test_combined_no_retention_and_large_stored_bytes(self):
        factory = self.replay_flight_data("test_log_group_filter_combined")
        p = self.load_policy(
            {
                "name": "log-group-no-retention-large",
                "resource": "aws.log-group",
                "filters": [
                    {
                        "type": "value",
                        "key": "RetentionInDays",
                        "value": "absent",
                    },
                    {
                        "type": "value",
                        "key": "StoredBytes",
                        "value": 104857600,
                        "op": "greater-than",
                    },
                ],
            },
            session_factory=factory,
        )
        resources = p.run()
        self.assertEqual(len(resources), 1)
        self.assertEqual(
            resources[0]["logGroupName"], "/aws/lambda/no-retention-large"
        )
        self.assertNotIn("RetentionInDays", resources[0])
        self.assertEqual(resources[0]["StoredBytes"], 209715200)

    def test_pascal_case_aliases_present(self):
        factory = self.replay_flight_data("test_log_group_filter_stored_bytes")
        p = self.load_policy(
            {
                "name": "log-group-check-aliases",
                "resource": "aws.log-group",
            },
            session_factory=factory,
        )
        resources = p.run()
        self.assertEqual(len(resources), 3)
        for r in resources:
            self.assertIn("storedBytes", r)
            self.assertIn("StoredBytes", r)
            self.assertEqual(r["storedBytes"], r["StoredBytes"])
        with_retention = [r for r in resources if "retentionInDays" in r]
        self.assertTrue(len(with_retention) > 0)
        for r in with_retention:
            self.assertIn("RetentionInDays", r)
            self.assertEqual(r["retentionInDays"], r["RetentionInDays"])
        without_retention = [r for r in resources if "retentionInDays" not in r]
        self.assertTrue(len(without_retention) > 0)
        for r in without_retention:
            self.assertNotIn("RetentionInDays", r)
