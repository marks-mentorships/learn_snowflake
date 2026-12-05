# Service users and key pairs

Programs connect to Snowflake too: a scheduled load, a dbt job, the AI agent you build later. They should not borrow your login. Each one gets its own user, with its own role, that signs in without a person.

## Service users

A user's `TYPE` says whether it is a person or a program. The main types are:

| Type | For |
|---|---|
| `PERSON` | A human. The default |
| `SERVICE` | A program that runs with no person present |
| `LEGACY_SERVICE` | Like `SERVICE`, but still allows a password. Being deprecated |

There is also `SERVICE_AGENT`, for AI agents with their own identity. The course uses `SERVICE`.

A `SERVICE` user cannot log in with a password and cannot enroll in MFA, because there is no one to approve a prompt. It cannot have a `PASSWORD`, `FIRST_NAME` or `LAST_NAME`. It signs in with a key pair, a programmatic access token (PAT), or workload identity federation.

The course uses a key pair. A PAT for a `SERVICE` user needs a network policy first, and as Stage 0 explained, a network policy that locks the account to your home IP address is more setup than a trial needs.

## Why not a password

A password is a shared secret. It travels to Snowflake on every login and sits in every config file that uses it. Anyone who copies it can log in.

A key pair has two halves:

- The **private key** stays on your machine. It is never sent anywhere.
- The **public key** is stored on the Snowflake user. It is safe to share.

To log in, the client signs a short token, a JSON Web Token (JWT), with the private key. Snowflake checks the signature with the public key. A stolen copy of the public key lets no one in.

![The private key learn_svc.p8 stays in ~/.snowflake/keys/ and signs a JWT, and Snowflake checks that signature with the public key stored on the service user LEARN_SVC.](../../images/stage2/key_pair_auth/key_pair.png)

## Make the key pair

Make the keys in `~/.snowflake/keys/`, outside the course folder:

```bash
mkdir -p ~/.snowflake/keys && chmod 700 ~/.snowflake/keys
openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out ~/.snowflake/keys/learn_svc.p8 -nocrypt
chmod 600 ~/.snowflake/keys/learn_svc.p8
openssl rsa -in ~/.snowflake/keys/learn_svc.p8 -pubout
```

The last command prints the public key between `-----BEGIN PUBLIC KEY-----` and `-----END PUBLIC KEY-----`. Snowflake wants only the body, on one line. This prints it that way:

```bash
openssl rsa -in ~/.snowflake/keys/learn_svc.p8 -pubout | grep -v -- '-----' | tr -d '\n'
```

`-nocrypt` writes the private key without a passphrase, which keeps the course simple. For real work Snowflake suggests an encrypted key: drop `-nocrypt`, add `-v2 aes-256-cbc`, and give the passphrase to the client.

The course `.gitignore` ignores `*.p8`, but the key should never be in the course folder in the first place.

## Give the public key to the user

The exercise creates `LEARN_SVC` and then sets its properties:

```sql
ALTER USER LEARN_SVC SET
  TYPE = SERVICE
  DEFAULT_ROLE = LEARN_READER
  DEFAULT_WAREHOUSE = LEARN_WH
  RSA_PUBLIC_KEY = '<paste the public key body here>';
GRANT ROLE LEARN_READER TO USER LEARN_SVC;
```

`DEFAULT_ROLE` only names the role a session starts in. It does not grant the role, so the `GRANT` is still needed.

`DESC USER LEARN_SVC` shows the result. `RSA_PUBLIC_KEY_FP` holds the key's fingerprint, which starts with `SHA256:`. `SHOW GRANTS TO USER LEARN_SVC` lists the user's roles in its `role` column.

Snowflake also has named key pairs (`ALTER USER ... ADD KEY PAIR`), which add role limits and expiry. The exercise uses `RSA_PUBLIC_KEY`, which the checker reads through `RSA_PUBLIC_KEY_FP`.

## Connect as the service user

Add a second block to `~/.snowflake/connections.toml`, under your `[learn]` block:

```toml
[learn_svc]
account = "myorg-myaccount"
user = "LEARN_SVC"
authenticator = "SNOWFLAKE_JWT"
private_key_file = "/Users/YOUR_NAME/.snowflake/keys/learn_svc.p8"
role = "LEARN_READER"
warehouse = "LEARN_WH"
```

Use the same `account` as `[learn]` and the full path to your key. Test it after the exercise passes:

```bash
snow connection test -c learn_svc
```

`snowflake-learn` keeps using `[learn]` for its checks. `[learn_svc]` is the login a program would use.

## Common pitfalls

- **Pasting the BEGIN and END lines, or line breaks.** `RSA_PUBLIC_KEY` takes the body only, on one line.
- **Pasting the private key.** Only the public key goes into Snowflake or into any file in the course folder.
- **Setting DEFAULT_ROLE without a GRANT.** The user cannot use a role it does not hold.
- **Keeping the key in the course folder.** Keep it in `~/.snowflake/keys/` with `chmod 600`.
- **Using a person's user for a program.** It breaks when that person turns on MFA or leaves.

## Walkthrough

1. Make the key pair in `~/.snowflake/keys/`.
2. Open `exercises/stage2/service_user.sql` and paste the public key body where the header shows.
3. Create `LEARN_SVC`, set its properties and key, and grant it `LEARN_READER`. Press `v`.
4. Add the `[learn_svc]` block and run `snow connection test -c learn_svc`.
