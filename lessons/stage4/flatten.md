# FLATTEN

A `placed` event holds its items as an array. Order 3 bought two items:

```json
{"order_id": 3, "event": "placed", "at": "2018-08-05T12:23:17+00:00", "items": [{"sku": "SKU-105", "qty": 1, "price": 46.83}, {"sku": "SKU-368", "qty": 3, "price": 73.24}]}
```

A report on items needs one row per item, not one row per event: two rows for order 3. `FLATTEN` does that: it turns an array into rows.

## The FLATTEN function

`FLATTEN` is a table function. It takes a `VARIANT`, an `OBJECT` or an `ARRAY` and returns one row per element:

```sql
SELECT * FROM TABLE(FLATTEN(INPUT => PARSE_JSON('[77, 88]')));
```

Every row it returns has the same six columns:

| Column | What it holds |
|---|---|
| `SEQ` | A number for the input row. Unique, but not in any order and not gap-free |
| `KEY` | For an object, the key of this element. `NULL` for an array |
| `PATH` | The path to this element, such as `[0]` |
| `INDEX` | For an array, the position of this element, from 0. `NULL` for an object |
| `VALUE` | The element itself |
| `THIS` | The array or object being flattened |

The arguments are named:

| Argument | What it does | Default |
|---|---|---|
| `INPUT` | The value to flatten | Required |
| `PATH` | A path inside `INPUT` to flatten instead | Empty, the whole value |
| `OUTER` | Keep one row of `NULL`s for an input with nothing to flatten | `FALSE` |
| `RECURSIVE` | Flatten nested values too | `FALSE` |

## LATERAL: one array per row

To flatten a column, join the table to `FLATTEN` with `LATERAL`. `LATERAL` lets the function read the row on its left, so each event is flattened on its own and its other columns are repeated on every item row:

```sql
SELECT e.v:order_id::INTEGER        AS ORDER_ID,
       f.value:sku::STRING          AS SKU,
       f.value:qty::INTEGER         AS QTY,
       f.value:price::NUMBER(10,2)  AS PRICE
  FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS e,
       LATERAL FLATTEN(input => e.v:items) f;
```

`f.value` is one item object, so `f.value:sku` reads its `sku`. The 40 `placed` events hold 82 items, so the result has 82 rows.

![LATERAL FLATTEN turns order 3's items array into two rows, SKU-105 with quantity 1 at 46.83 and SKU-368 with quantity 3 at 73.24, and the 40 placed events give 82 item rows.](../../images/stage4/flatten/one_row_per_item.png)

## OUTER => TRUE

The 77 `shipped`, `completed` and `returned` events have an empty `items` list. By default `FLATTEN` returns nothing for them, so they drop out of the result, the way an inner join drops rows with no match.

`OUTER => TRUE` keeps them. Each one gets a single row with `NULL` in `KEY`, `INDEX` and `VALUE`, like a left join:

```sql
  FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS e,
       LATERAL FLATTEN(input => e.v:items, outer => TRUE) f;
```

That query returns 82 + 77 = 159 rows. Use `OUTER => TRUE` when every input row must appear, for example to count events with no items. The exercise wants items only, so it leaves `OUTER` at `FALSE`.

## Nested arrays

When an element holds another array, chain a second `LATERAL FLATTEN` that reads the first one's `VALUE`:

```sql
  FROM t,
       LATERAL FLATTEN(input => t.v:orders) o,
       LATERAL FLATTEN(input => o.value:items) i
```

## Common pitfalls

- **Reading the element from the table.** The item is in `f.value`, not in `e.v`.
- **Forgetting LATERAL with a column.** `FLATTEN` must see the row it flattens.
- **Expecting every event back.** Without `OUTER => TRUE`, rows with an empty array disappear.
- **Wrong key case.** `e.v:Items` is `NULL`, so nothing is flattened and the result is empty.

## Walkthrough

1. Open `exercises/stage4/flatten_items.sql`. Flatten `v:items` and select the four columns. Press `v`: 82 rows.
2. Add `outer => TRUE` and run the query again: 159 rows. Take it out before you press `v` again.
