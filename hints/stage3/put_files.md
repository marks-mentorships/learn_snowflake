## Hint 1

Three `PUT` statements after the `USE` lines, one per file. `PUT` copies a file from your machine to an internal stage.

`v` runs the exercise from the course folder, the one with `curriculum.yaml` in it. A path like `file://data/raw_orders.csv` is read from there. If you run the file yourself, with `snow sql -f`, run it from the same folder.

This exercise needs the stage `LEARN_SNOWFLAKE.RAW.LANDING`. If it is missing, finish "Create a file format and a stage" first.

## Hint 2

The shape of one upload:

```sql
PUT file://data/<file>.csv @LEARN_SNOWFLAKE.RAW.LANDING AUTO_COMPRESS = TRUE OVERWRITE = TRUE;
```

`@` marks a stage name. `AUTO_COMPRESS = TRUE` gzips the file, so the stage holds `raw_orders.csv.gz`. `OVERWRITE = TRUE` replaces an earlier upload of the same name, so the file is safe to run twice.

## Hint 3

The full file after the `USE` lines:

```sql
PUT file://data/raw_customers.csv @LEARN_SNOWFLAKE.RAW.LANDING AUTO_COMPRESS = TRUE OVERWRITE = TRUE;
PUT file://data/raw_orders.csv @LEARN_SNOWFLAKE.RAW.LANDING AUTO_COMPRESS = TRUE OVERWRITE = TRUE;
PUT file://data/raw_payments.csv @LEARN_SNOWFLAKE.RAW.LANDING AUTO_COMPRESS = TRUE OVERWRITE = TRUE;
```

If a `PUT` says the file does not exist, it ran from another folder: check that `data/raw_orders.csv` is in the course folder. To see what the checker reads, run `LIST @LEARN_SNOWFLAKE.RAW.LANDING;`. The `name` column shows `landing/raw_customers.csv.gz` and the other two.
