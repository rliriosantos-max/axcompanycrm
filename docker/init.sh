#!bin/bash

if [ -d "/home/frappe/frappe-bench/apps/frappe" ]; then
    echo "Bench already exists, skipping init"
    cd frappe-bench
    bench start
else
    echo "Creating new bench..."
fi

bench init --skip-redis-config-generation frappe-bench --version version-15

cd frappe-bench

# Use containers instead of localhost
bench set-mariadb-host mariadb
bench set-redis-cache-host redis://redis:6379
bench set-redis-queue-host redis://redis:6379
bench set-redis-socketio-host redis://redis:6379

# Remove redis from Procfile (keep watch, for frontend hot-reload in dev)
sed -i '/redis/d' ./Procfile

# bench get-app only understands git URLs/shorthands, not local filesystem
# paths, so we can't point it at /workspace directly. Instead: symlink our
# mounted repo into apps/crm ourselves and register it the same way get-app
# would (apps.txt + editable pip install), so edits made on the host are
# picked up immediately without any extra step.
ln -s /workspace apps/crm
echo "crm" >> apps.txt
./env/bin/pip install --quiet -e apps/crm

bench new-site crm.localhost \
    --force \
    --mariadb-root-password 123 \
    --admin-password admin \
    --no-mariadb-socket

bench --site crm.localhost install-app crm
bench --site crm.localhost set-config developer_mode 1
bench --site crm.localhost set-config mute_emails 1
bench --site crm.localhost set-config server_script_enabled 1
bench --site crm.localhost clear-cache
bench use crm.localhost

bench start