#!/usr/bin/python3
"""Set the Znuny administrator ('root@localhost') password

Option:
    --pass=     unless provided, will ask interactively
    --email=    initial support sender address, unless already customized
    --auto-run= indicate unattended initialization
    --generated-preseed= indicate that the generic preseed was generated

"""

import sys
import getopt
import subprocess

from libinithooks.dialog_wrapper import Dialog


def usage(s=None):
    if s:
        print("Error:", s, file=sys.stderr)
    print("Syntax: %s [options]" % sys.argv[0], file=sys.stderr)
    print(__doc__, file=sys.stderr)
    sys.exit(1)

def main():
    try:
        opts, args = getopt.gnu_getopt(sys.argv[1:], "h", [
            'help', 'pass=', 'email=', 'auto-run=', 'generated-preseed='])
    except getopt.GetoptError as e:
        usage(e)

    password = ""
    email = ""
    auto_run = ""
    generated_preseed = ""
    for opt, val in opts:
        if opt in ('-h', '--help'):
            usage()
        elif opt == '--pass':
            password = val
        elif opt == '--email':
            email = val
        elif opt == '--auto-run':
            auto_run = val
        elif opt == '--generated-preseed':
            generated_preseed = val

    if not password:
        d = Dialog('TurnKey Linux - First boot configuration')
        password = d.get_password(
            "Znuny Password",
            "Enter a new password for the Znuny 'root@localhost' account.")

    subprocess.run(
        [
            '/usr/sbin/runuser', '-u', 'otrs', '--',
            '/usr/bin/env', 'LC_ALL=C.UTF-8',
            '/usr/share/otrs/bin/otrs.Console.pl',
            'Admin::User::SetPassword', 'root@localhost', password,
        ],
        check=True,
    )

    # Reconfiguration must not overwrite an administrator's chosen sender.
    command = ['/usr/sbin/runuser', '-u', 'otrs', '--',
               '/usr/bin/perl', '/usr/lib/inithooks/bin/znuny-sender.pl']
    state = subprocess.run(command, check=True, capture_output=True, text=True)
    if state.stdout.strip() == 'default':
        # Headless initialization supplies this generic placeholder. Leave
        # the default in place so the first interactive login asks for the
        # actual support address instead of treating it as administrator data.
        if auto_run and generated_preseed and email == 'admin@example.com':
            return
        if not email:
            d = Dialog('TurnKey Linux - First boot configuration')
            email = d.get_email(
                'Znuny Support Email',
                'Enter the email address Znuny should use when replying to customers.')
        if not email:
            raise SystemExit('A support email address is required to send Znuny replies.')
        subprocess.run(command + [email], check=True)


if __name__ == "__main__":
    main()
