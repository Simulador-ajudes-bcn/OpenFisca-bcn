# -*- coding: utf-8 -*-

import argparse
import sys
from openfisca_core.scripts import openfisca_command


def main():
    parser = argparse.ArgumentParser(conflict_handler='resolve')
    parser.add_argument('--debugserver', type=str, help='Debug server ip', required=False)
    args, unknown = parser.parse_known_args()
    if args.debugserver:
        sys.argv.remove('--debugserver')
        sys.argv.remove(args.debugserver)
    sys.argv.insert(1, 'serve')
    sys.exit(openfisca_command.main())


if __name__ == "__main__":
    main()
