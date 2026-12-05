# Roles and grants

Snowflake's model gives privileges to roles, and roles to users. This is role-based access control, and every `GRANT` in this stage follows it.

## Privileges, roles and users

- A **privilege** is one allowed action on one object, like `USAGE` on a warehouse or `SELECT` on a table.
- A **role** holds a set of privileges.
- A **user** holds one or more roles. A session runs as one primary role at a time.

When you create an object, the role you are using becomes its owner. The owner holds the `OWNERSHIP` privilege and can grant access to others.

## Role hierarchy

A role can be granted to another role:

```sql
GRANT ROLE LEARN_READER TO ROLE LEARN_ROLE;
```

The role after `TO ROLE` is the parent. It inherits every privilege of the role it received, and of every role below that. Here, `LEARN_ROLE` can do everything `LEARN_READER` can. `LEARN_READER` gains nothing from `LEARN_ROLE`.

Owning a role is not the same as inheriting from it. The role that created `LEARN_READER` owns it but does not get its privileges unless it is above it in the hierarchy.

`SHOW GRANTS TO ROLE LEARN_ROLE` lists a granted role as a row with `privilege` `USAGE`, `granted_on` `ROLE` and the child role in `name`.

![LEARN_READER is granted to LEARN_ROLE and LEARN_ROLE to SYSADMIN, so privileges flow up the tree and LEARN_READER gains nothing from the roles above it.](../../images/stage2/roles_grants/role_tree.png)

## System roles

Every account comes with these roles:

| Role | What it is for |
|---|---|
| `ACCOUNTADMIN` | The top role. It holds `SYSADMIN` and `SECURITYADMIN`. Give it to very few people |
| `SECURITYADMIN` | Manages grants. It holds the global `MANAGE GRANTS` privilege and inherits `USERADMIN` |
| `USERADMIN` | Creates and manages users and roles |
| `SYSADMIN` | Creates warehouses and databases. Custom roles should sit under it |
| `PUBLIC` | Granted to every user and every role. Anything it owns, everyone can use |

Snowflake recommends granting the top of your custom role tree to `SYSADMIN`. Then system administrators can manage every object those roles own. That is why Stage 0 ran:

```sql
GRANT ROLE LEARN_ROLE TO ROLE SYSADMIN;
```

After this stage the course tree is `SYSADMIN`, then `LEARN_ROLE`, then `LEARN_READER`.

## Which role runs the exercises

In a team account you would create roles and users as `USERADMIN` and grant as `SECURITYADMIN`. The course objects from Stage 0 are owned by `ACCOUNTADMIN`, so the Stage 2 exercises keep using `ACCOUNTADMIN` and every course object has one owner on your one-person trial.

## Make it safe to run again

`CREATE ROLE IF NOT EXISTS` makes the role only when it is missing. A `GRANT` that already exists changes nothing, so the file has the same end state every time you run it. Avoid `CREATE OR REPLACE ROLE`. It drops the role and every grant on it.

## Common pitfalls

- **Granting the wrong way round.** `GRANT ROLE LEARN_ROLE TO ROLE LEARN_READER` puts the course role under the read-only role. Read it as "give the child to the parent".
- **Creating a role and never granting it.** A role that is not granted to a user or to a parent role is useless. A custom role that is not under `SYSADMIN` is also out of reach of system administrators.
- **Doing daily work as ACCOUNTADMIN.** It can do anything, including mistakes. Use it for setup only.
- **Replacing a role.** `CREATE OR REPLACE ROLE` loses its grants.

## Walkthrough

1. Open `exercises/stage2/reader_role.sql`.
2. Create `LEARN_READER` and grant it to `LEARN_ROLE`.
3. Press `v` to verify.
