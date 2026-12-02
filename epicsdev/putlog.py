"""PVAccess text logger server: writes text from PV `dump` to a file."""
# pylint: disable=invalid-name
__version__= 'v3.4.2 2026-12-02'# use with epicsdev version 3.4.2

import argparse
import threading

from epicsdev import epicsdev as edev

class C_:
    """Module-local storage."""
    logfile = None
    server = None
    lock = threading.Lock()

def set_dump(value, *_):
    """Append text written to `dump` PV into the selected log file."""
    text = str(value)
    with C_.lock:
        C_.logfile.write(text)
        if not text.endswith("\n"):
            C_.logfile.write("\n")
        C_.logfile.flush()
    edev.publish('dump', text)

def myPVDefs():
    """PV definitions for putlog server."""
    F = 'features'
    T = 'type'
    SET = 'setter'
    return [
        ['dump', 'Text to append to log file', '', {F: 'W', T: str, SET: set_dump}],
    ]

def main():
    """Program entry point."""
    parser = argparse.ArgumentParser(description = __doc__,
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
        epilog=f'{__version__}, epicsdev:{edev.__version__}')
    parser.add_argument('logfile', nargs='?', default='/tmp/putlog.log', help=
        'Path to file where text written to the dump PV is appended.')
    parser.add_argument('-l', '--list', nargs='?', default='/tmp/pvlist', help=(
        'Directory to save list of all generated PVs. If given without argument, then no list is saved.'))
    parser.add_argument('-p', '--prefix', default='putlog:', help='PV prefix')
    parser.add_argument('-v', '--verbose', action='count', default=0, help=
        'Show more log messages (-vv: more).')
    pargs = parser.parse_args()

    C_.logfile = open(pargs.logfile, 'a', encoding='utf-8')

    pvs = edev.init_epicsdev(pargs.prefix, myPVDefs(), pargs.verbose, listDir=pargs.list)

    edev.set_server('Start')

    C_.server = edev.Server(providers=[pvs])
    edev.printi(f'Server started with prefix {pargs.prefix}, writing dump text to {pargs.logfile}')

    try:
        edev.init_server(C_.server)
        edev.printi(f'Server started. Sleeping per cycle: {repr(edev.pvv("sleep"))} S.')
        while True:
            state = edev.serverState()
            if state.startswith('Exit'):
                # Server is exiting, so we break out of the loop.
                break
            # Sleep for a short duration to avoid busy-waiting.
            edev.sleep()
    except KeyboardInterrupt:
        edev.printi('Server interrupted and is exiting')
    finally:
        edev.cleanup_server(C_.server)
    edev.printi('Server is exited')

if __name__ == '__main__':
    main()
