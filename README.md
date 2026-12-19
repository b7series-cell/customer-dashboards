# Customer dashboards

Each Studio CRA customer signs in on one page (`index.html`) and sees only their own Google Ads and website results.

## How the login protects the data

GitHub Pages can't check passwords, so the data is encrypted instead:

- `tools/add_user.py` turns the username and password into an AES-256 key (PBKDF2-SHA256, 600,000 rounds, random salt) and encrypts that customer's data with it.
- `data/` holds only the encrypted files. Each file name comes from a hash of the username, so the names don't say whose data it is.
- The page decrypts in the browser. A wrong username or password can't open anything.
- Passwords and plain data are never committed (`private/` is in `.gitignore`).

Anyone can download the encrypted files, so use long passwords for real customers: a short word could be guessed by someone determined.

## Add or refresh a customer (on the PC, in `C:\Claude\customer-pages`)

```
pip install cryptography
python tools/make_client_data.py "ONE CALL MGMT, LLC" onecall      # reads C:\Claude\Ads\*.csv (Google, Meta, GA4)
python tools/add_user.py <username> private/onecall.json            # asks for the password
```

Then commit the new or changed file in `data/` and push. Change history is left out of customer pages on purpose.

## Moving to a server later

The page and `data/` are plain static files, so they can be served from any web server (for example a DigitalOcean droplet) as they are. A server could later add a real login and a refresh button.
