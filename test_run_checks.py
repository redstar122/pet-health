import hashlib
import csv
import datetime
import os
import sys

import main

SUCCESS = True

print('Running PawHealth smoke checks')

# 1) Summary
print('\nSummary (from module):')
main.print_summary()

# 2) Check users and credentials
print('\nChecking users and credentials:')
users_path = main.USERS_FILE
if not os.path.exists(users_path):
    print('  - users file missing')
    SUCCESS = False
else:
    found = {}
    with open(users_path, 'r') as f:
        for line in f:
            parts = line.strip().split(':')
            if len(parts) == 3:
                found[parts[0]] = parts[1:]
    for uname, pwd in [('admin', 'admin123'), ('user', 'user123')]:
        if uname not in found:
            print(f'  - {uname} not found')
            SUCCESS = False
        else:
            hashed = hashlib.sha256(pwd.encode()).hexdigest()
            if hashed != found[uname][0]:
                print(f'  - {uname} password mismatch')
                SUCCESS = False
            else:
                print(f'  - {uname} credentials OK')

# 3) Check CSV headers
print('\nChecking CSV headers:')
CSV_FILES = {
    'pets': main.PETS_FILE,
    'pet_accounts': main.PET_ACCOUNTS_FILE,
    'vaccinations': main.VACCINATIONS_FILE,
    'appointments': main.APPOINTMENTS_FILE,
}
for name, path in CSV_FILES.items():
    if not os.path.exists(path):
        print(f'  - {name}: MISSING ({path})')
        SUCCESS = False
        continue
    with open(path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
            print(f'  - {name}: header OK -> {header}')
        except StopIteration:
            print(f'  - {name}: EMPTY')
            SUCCESS = False

# 4) Validate date formats in vaccinations and appointments
print('\nValidating date formats:')
for path, col_idx, fmt in [
    (main.VACCINATIONS_FILE, 3, '%Y-%m-%d'),
    (main.APPOINTMENTS_FILE, 2, '%Y-%m-%d'),
]:
    if not os.path.exists(path):
        continue
    bad = 0
    with open(path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader, None)
        for i, row in enumerate(reader, start=2):
            if len(row) <= col_idx:
                continue
            val = row[col_idx].strip()
            if not val:
                continue
            try:
                datetime.datetime.strptime(val, fmt)
            except Exception:
                print(f'  - {os.path.basename(path)} line {i}: invalid date -> "{val}"')
                bad += 1
    if bad == 0:
        print(f'  - {os.path.basename(path)}: all dates OK')
    else:
        SUCCESS = False

print('\nSmoke checks complete.')
if not SUCCESS:
    print('One or more checks failed.')
    sys.exit(2)
else:
    print('All smoke checks passed.')
    sys.exit(0)
