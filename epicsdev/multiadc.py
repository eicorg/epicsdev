"""Simulated multi-channel ADC device server using epicsdev module."""
# pylint: disable=invalid-name
# pylint: disable=line-too-long
__version__= 'v3.4.2 2026-12-01'# using epicsdev 3.4.1
from dataclasses import dataclass
import time
import argparse
import numpy as np

from epicsdev import epicsdev as edev

def myPVDefs():
    """Return list of PV definitions"""
    # abbreviations for PV definition dictionary keys
    F, T, U, LL, LH = 'features', 'type', 'units', 'limitLow', 'limitHigh'
    SET = 'setter'
    alarm = {'valueAlarm':{'lowAlarmLimit':-9., 'highAlarmLimit':9.}}

    # Define PVs for the multi-channel ADC server.
    pvDefs = [
#['externalControl', 'Name of external PV, which controls the server',
#    'Start Stop Clear Exit Started Stopped Exited'.split(), {F:'W'}],
['noiseLevel',  'Noise amplitude', 1.E-4, {SET:set_noise, U:'V'}],
['tAxis',       'Full scale of horizontal axis', [0.], {U:'S'}],
['recordLength','Max number of points', 100,
    {F:'W', T:'u32', LL:4, LH:1000000, SET:set_recordLength}],
['alarm', 'PV with alarm', 0, {F:'WA', U:'du',**alarm}],
    ]

    # Templates for channel-related PVs. Important: SPV cannot be used in this list!
    ChannelTemplates = [
['c0$VoltsPerDiv',  'Vertical scale',       1E-3, {F:'W'}, {U:'V/du'}],
#['c0$VoltOffset',  'Vertical offset',       (1E-3,), {U:'V/du'}],
['c0$Waveform', 'Waveform array',           [0.], {U:'du'}],
['c0$Mean',     'Mean of the waveform',     0., {F:'A', U:'du'}],
['c0$Peak2Peak','Peak-to-peak amplitude',   0., {F:'A', U:'du', **alarm}],
    ]
    # extend PvDefs with channel-related PVs
    for ch in range(pargs.channels):
        for pvdef in ChannelTemplates:
            newpvdef = pvdef.copy()
            newpvdef[0] = pvdef[0].replace('0$',f'{ch+1:02}')
            newpvdef[2] = pvdef[2]
            pvDefs.append(newpvdef)
    return pvDefs

timer = time.perf_counter
nPatterns = 100 # number of waveform patterns.
rng = np.random.default_rng(nPatterns)
ElapsedTime = {'publish': 0.,'update': 0.}

@dataclass(slots=True)
class C_():
    """Class to hold module-level variables."""
    cyclesSinceUpdate = 0

def set_recordLength(value):
    """Record length have changed. The tAxis should be updated accordingly."""
    edev.printi(f'Setting tAxis to {value}')
    edev.publish('tAxis', np.arange(value)*1.E-6)
    edev.publish('recordLength', value)
    set_noise(edev.pvv('noiseLevel')) # Re-initialize noise array, because its size depends on recordLength

def set_noise(level):
    """Noise level have changed. Update noise array."""
    v = float(level)
    recordLength = edev.pvv('recordLength')
    ts = timer()

    pargs.noise = np.random.normal(scale=0.5*level, size=recordLength+nPatterns)# 45ms/1e6 points
    edev.printi(f'Noise array[{len(pargs.noise)}] updated with level {v:.4g} V. in {timer()-ts:.4g} S.')
    edev.publish('noiseLevel', level)

# def set_externalControl(value):
#     """External control PV have changed. Control the server accordingly."""
#     pvname = str(value)
#     if pvname in (None,'0'):
#         edev.printi('External control is not activated.')
#         return
#     edev.printi(f'External control PV: {pvname}')
#     ctxt = edev.Context('pva')
#     try:
#         r = ctxt.get(pvname, timeout=0.5)
#     except TimeoutError:
#         edev.printi(f'Cannot connect to external control PV {pvname}.')
#         sys.exit(1)

def init(recordLength):
    """Testing function. Do not use in production code."""
    set_recordLength(recordLength)
    #set_externalControl(pargs.prefix + pargs.external)

def poll():
    """Example of polling function"""
    #pattern = C_.cycle % nPatterns# produces sliding
    C_.cyclesSinceUpdate += 1
    cycle = edev.pvv('cycle')
    edev.printvv(f'cycle {repr(cycle)}')
    edev.publish('cycle', cycle + 1)
    for ch in range(pargs.channels):
        pattern = rng.integers(0, nPatterns)
        chstr = f'c{ch+1:02}'
        ts = timer()
        wf = pargs.noise[pattern:pattern+edev.pvv('recordLength')].copy()
        #print(f'ch{ch}, {pattern}: {wf[0], wf.sum(), wf.mean(), np.mean(wf)}')
        wf /= edev.pvv(f'{chstr}VoltsPerDiv')
        #wf += edev.pvv(f'{chstr}Offset')
        wf += ch
        peak2peak = np.ptp(wf)
        mean = np.mean(wf)
        ts1 = timer()
        ElapsedTime['update'] = ts1 - ts
        edev.publish(f'{chstr}Waveform', wf)
        edev.publish(f'{chstr}Peak2Peak', peak2peak)
        edev.publish(f'{chstr}Mean', mean)
        ElapsedTime['publish'] = timer() - ts1# this time will depend on how many clients are connected and how many PVs are being published

def periodic_update():
    """Function called periodically in the main server loop."""
    wf = edev.pvv('c01Waveform')
    edev.printv(f'{time.strftime("%m%d:%H%M%S")} Elapsed milliseconds during last {C_.cyclesSinceUpdate} cycles:'
        f'{[(name, round(v*1000,4)) for name, v in ElapsedTime.items()]}'
        f',  total size of all waveforms is {pargs.channels * pargs.npoints * wf.itemsize / 1024} KB')
    C_.cyclesSinceUpdate = 0
    for key in ElapsedTime:
        ElapsedTime[key] = 0.

# Argument parsing
parser = argparse.ArgumentParser(description = __doc__,
    formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    epilog=f'{__version__}, epicsdev:{edev.__version__}')
parser.add_argument('-a', '--autosave', nargs='?', default='', help=
'Autosave control. If omitted, autosave is enabled with default directory.')
parser.add_argument('-c', '--recall', action='store_false', help=
'If given: do not restore initial PV values from autosave cache.')
parser.add_argument('-C', '--channels', type=int, default=6, help=
'Number of channels per device, each channel hosts a waveform, its mean and peak2peak amplitude')
# parser.add_argument('-e', '--external', help=
# 'Name of external PV, which controls the server, if 0 then it will be <device>0:')
parser.add_argument('-l', '--list', nargs='?', default='/tmp/pvlist', help=(
'Directory to save list of all generated PVs. If given without argument, then no list is saved.'))
parser.add_argument('-i', '--instance', default='0', help=
'Device index, the PV name will be <device><index>:') 
parser.add_argument('-p', '--putlogPV', nargs='?', default='putlog:dump', help=
'PV name for logging put operations. If given without argument, then putlog is disabled')
parser.add_argument('-v', '--verbose', action='count', default=0, help=
'Show more log messages (-vv: show even more)') 
parser.add_argument('device', nargs='?', default='multiadc:', help=
'Device name, the prefix for all generated PVs <prefix><instance>:')

# These arguments are optional and can be modified at runtime using PVs.
parser.add_argument('-n', '--npoints', type=int, default=100, help=
'Number of points in each waveform')

pargs = parser.parse_args()
edev.printvv(f'pargs: {pargs}')

# Initialize epicsdev and PVs
pargs.prefix = f'{pargs.device}{pargs.instance}:'
PVs = edev.init_epicsdev(pargs.prefix, myPVDefs(), pargs.verbose,
    serverStateChanged=None,
    listDir=pargs.list,
    autosaveDir=pargs.autosave,
    recall=pargs.recall,
    putlogPV=pargs.putlogPV)

# Initialize the device, using pargs if needed. That can be used to set the number of points in the waveform, for example.
init(pargs.npoints)

# Start the server and print initial status.
edev.publish('VERSION', __version__)
edev.set_server('Start')
server = edev.Server(providers=[PVs])
edev.printi((f'Server for {pargs.prefix} started. Sleeping per cycle: '
                f'{repr(edev.pvv("sleep"))} S.'))

try:
    edev.init_server(server)
    edev.printi(f'Server started. Sleeping per cycle: {repr(edev.pvv("sleep"))} S.')
    while True:
        state = edev.serverState()
        if state.startswith('Exit'):
            break
        if not state.startswith('Stop'):
            poll()
        if not edev.sleep():# Sleep and update performance metrics periodically
            periodic_update()
except KeyboardInterrupt:
    edev.printi('Server interrupted and is exiting')
finally:
    #printi('Server cleanup starting', file=sys.stderr, flush=True)
    edev.cleanup_server(server)
edev.printi('Server is exited')
