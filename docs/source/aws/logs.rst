CloudWatch Logs
===============

Cloud Custodian provides filters and actions for managing CloudWatch Log Groups.

Retention Filter
----------------

The ``retention`` filter selects log groups based on their retention period
(``retentionInDays``). When no retention policy is configured on a log group,
the attribute is absent from the resource. Use ``value: absent`` to find groups
without a retention policy.

.. code-block:: yaml

    policies:
      - name: log-groups-no-retention
        description: Find log groups with no retention policy
        resource: aws.log-group
        filters:
          - type: retention
            value: absent
        actions:
          - type: retention
            days: 14

      - name: log-groups-retention-over-90
        description: Find log groups with retention over 90 days
        resource: aws.log-group
        filters:
          - type: retention
            op: greater-than
            value: 90

Size Filter
-----------

The ``size`` filter selects log groups based on their stored size in bytes
(``storedBytes``). When ``storedBytes`` is missing from a resource, it is
treated as 0.

.. code-block:: yaml

    policies:
      - name: log-groups-over-100mb
        description: Find log groups larger than 100 MB
        resource: aws.log-group
        filters:
          - type: size
            op: greater-than
            value: 100000000

      - name: log-groups-empty
        description: Find log groups with no stored data
        resource: aws.log-group
        filters:
          - type: size
            value: 0

Combining Filters
-----------------

The retention and size filters can be combined to target specific scenarios,
such as enforcing a retention policy on log groups that have no retention set
and contain significant data.

.. code-block:: yaml

    policies:
      - name: enforce-retention-on-large-groups
        description: |
          Set 90-day retention on log groups that have no retention
          policy and are larger than 100 MB.
        resource: aws.log-group
        filters:
          - type: retention
            value: absent
          - type: size
            op: greater-than
            value: 100000000
        actions:
          - type: retention
            days: 90
