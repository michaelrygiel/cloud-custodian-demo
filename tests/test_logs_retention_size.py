# Copyright The Cloud Custodian Authors.
# SPDX-License-Identifier: Apache-2.0
from .common import BaseTest


class TestLogGroupRetentionSizeFilters(BaseTest):

    def test_filter_stored_bytes_gt_threshold(self):
        factory = self.replay_flight_data("test_log_group_filter_stored_bytes")
        p = self.load_policy(
            {
                "name": "log-group-large",
                "resource": "aws.log-group",
                "filters": [
                    {
                        "type": "value",
                        "key": "storedBytes",
                        "value": 104857600,
                        "op": "greater-than",
                    }
                ],
            },
            session_factory=factory,
        )
        resources = p.run()
        self.assertEqual(len(resources), 1)
        self.assertEqual(
            resources[0]["logGroupName"], "/aws/lambda/large-group"
        )
        self.assertGreater(resources[0]["storedBytes"], 104857600)

    def test_filter_stored_bytes_eq_zero(self):
        factory = self.replay_flight_data(
            "test_log_group_filter_stored_bytes_zero"
        )
        p = self.load_policy(
            {
                "name": "log-group-empty",
                "resource": "aws.log-group",
                "filters": [
                    {
                        "type": "value",
                        "key": "storedBytes",
                        "value": 0,
                        "op": "eq",
                    }
                ],
            },
            session_factory=factory,
        )
        resources = p.run()
        self.assertEqual(len(resources), 1)
        self.assertEqual(
            resources[0]["logGroupName"], "/aws/lambda/empty-group"
        )
        self.assertEqual(resources[0]["storedBytes"], 0)

    def test_filter_retention_absent(self):
        factory = self.replay_flight_data(
            "test_log_group_filter_retention_absent"
        )
        p = self.load_policy(
            {
                "name": "log-group-no-retention",
                "resource": "aws.log-group",
                "filters": [
                    {
                        "type": "value",
                        "key": "retentionInDays",
                        "value": "absent",
                    }
                ],
            },
            session_factory=factory,
        )
        resources = p.run()
        self.assertEqual(len(resources), 2)
        names = {r["logGroupName"] for r in resources}
        self.assertEqual(
            names,
            {
                "/aws/lambda/no-retention",
                "/aws/lambda/also-no-retention",
            },
        )
        for r in resources:
            self.assertIsNone(r["retentionInDays"])

    def test_filter_retention_eq_value(self):
        factory = self.replay_flight_data(
            "test_log_group_filter_retention_value"
        )
        p = self.load_policy(
            {
                "name": "log-group-retention-90",
                "resource": "aws.log-group",
                "filters": [
                    {
                        "type": "value",
                        "key": "retentionInDays",
                        "value": 90,
                        "op": "eq",
                    }
                ],
            },
            session_factory=factory,
        )
        resources = p.run()
        self.assertEqual(len(resources), 1)
        self.assertEqual(
            resources[0]["logGroupName"], "/aws/lambda/medium-retention"
        )
        self.assertEqual(resources[0]["retentionInDays"], 90)

    def test_filter_no_retention_and_large_stored_bytes(self):
        factory = self.replay_flight_data(
            "test_log_group_filter_no_retention_large"
        )
        p = self.load_policy(
            {
                "name": "log-group-no-retention-large",
                "resource": "aws.log-group",
                "filters": [
                    {
                        "type": "value",
                        "key": "retentionInDays",
                        "value": "absent",
                    },
                    {
                        "type": "value",
                        "key": "storedBytes",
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
        self.assertIsNone(resources[0]["retentionInDays"])
        self.assertGreater(resources[0]["storedBytes"], 104857600)
