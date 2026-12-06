## Hint 1

Four statements after the `USE` lines: a copy, a `DELETE`, a `SET` and a second copy that reads the past.

Every DML statement on a table creates a new version of it. Snowflake keeps the old versions for the table's retention period, 1 day by default. `BEFORE(STATEMENT => '<query id>')` reads the table as it was just before that statement ran, so a query that names the `DELETE` sees all 99 rows again.

This exercise needs `RAW_ORDERS` with 99 rows. If it is missing, run `snowflake-learn catch-up 3`.

## Hint 2

The shape of the file:

```sql
CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.WORK.ORDERS_TT AS
SELECT * FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS;

DELETE FROM LEARN_SNOWFLAKE.WORK.ORDERS_TT WHERE ...;

SET del_qid = LAST_QUERY_ID();

CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.WORK.ORDERS_RESTORED AS
SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_TT BEFORE(STATEMENT => ...);
```

`LAST_QUERY_ID()` returns the ID of the previous statement in the session, so the `SET` has to come straight after the `DELETE`. A session variable is read with a `$` in front of its name. The status values are lower case: `'returned'`.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.WORK.ORDERS_TT AS
SELECT * FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS;

DELETE FROM LEARN_SNOWFLAKE.WORK.ORDERS_TT WHERE STATUS = 'returned';

SET del_qid = LAST_QUERY_ID();

CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.WORK.ORDERS_RESTORED AS
SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_TT BEFORE(STATEMENT => $del_qid);
```

`ORDERS_TT` ends with 95 rows: 4 orders are `returned`. `ORDERS_RESTORED` has all 99. `return_pending` is a different status, so its 2 orders stay. If `ORDERS_TT` still has 99, the `WHERE` matched nothing: check the spelling and case of `'returned'`. If `ORDERS_RESTORED` has 95, `del_qid` held the wrong query: the `SET` must be the statement right after the `DELETE`.

The file is safe to run again: `CREATE OR REPLACE` starts `ORDERS_TT` from 99 rows each time. It also replaces `ORDERS_RESTORED`, which resets the 7-day retention from "Set retention and use a transient table". Run that exercise again afterwards.
