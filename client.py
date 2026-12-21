"""Forward MCP JSON lines through the existing VMware shared folder."""
import os
import json
"""TIA V21 host adapter. No direct engineering access: use the server's guarded hmi_write."""
import json
import math
import threading

LAYOUT = 'hmi_dynamic_layout'
WIDGET = 'hmi_widget_bindings'
GEOMETRY = ['Left','Top','Width','Height','Visible']
CYCLES = ['T100ms','T500ms','T1s']
TEXT = dict(type='string',minLength=1,maxLength=128)
NUM = dict(type='number')
BOOL = dict(type='boolean')
# Generated from ProcessHMI Library V1.0 paramDef entries.
PARAMS = {'Angle': 'number', 'AutoMode': 'boolean', 'BodyColor': 'HmiColor', 'BottomOpen': 'boolean', 'CloseColor': 'HmiColor', 'CloseFB': 'boolean', 'Fault': 'boolean', 'FaultColor': 'HmiColor', 'Flip': 'boolean', 'HighAlarm': 'boolean', 'Interlock': 'boolean', 'Jacket': 'boolean', 'LeftOpen': 'boolean', 'Level': 'number', 'LevelMax': 'number', 'LevelMin': 'number', 'LiquidColor': 'HmiColor', 'LowAlarm': 'boolean', 'MixerRun': 'boolean', 'MixerSpeed': 'number', 'MovingColor': 'HmiColor', 'OpenColor': 'HmiColor', 'OpenFB': 'boolean', 'Position': 'number', 'RightOpen': 'boolean', 'Run': 'boolean', 'RunColor': 'HmiColor', 'ShowMixer': 'boolean', 'ShowMode': 'boolean', 'SightGlass': 'boolean', 'Speed': 'number', 'TankColor': 'HmiColor', 'Value': 'number'}
MODELS = {'ProcessHMI.FCV_ControlValve': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Flip', 'Position'], 'ProcessHMI.Instrument_FT': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Flip', 'Run', 'Value'], 'ProcessHMI.Instrument_LS': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Flip', 'Run'], 'ProcessHMI.Instrument_LT': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Flip', 'Run', 'Value'], 'ProcessHMI.Instrument_PT': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Flip', 'Run', 'Value'], 'ProcessHMI.Instrument_TT': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Flip', 'Run', 'Value'], 'ProcessHMI.Mixer_Agitator': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Flip', 'Run', 'Angle', 'Speed'], 'ProcessHMI.Motor_VFD': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Flip', 'Run', 'Angle', 'Speed'], 'ProcessHMI.Pipe_Elbow': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Flip', 'Run'], 'ProcessHMI.Pipe_Straight': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Flip', 'Run'], 'ProcessHMI.Pipe_Tee': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Flip', 'Run'], 'ProcessHMI.Pump_Centrifugal': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Flip', 'Run', 'Angle', 'Speed'], 'ProcessHMI.Tank_Buffer': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Level', 'LevelMin', 'LevelMax', 'LiquidColor', 'TankColor', 'HighAlarm', 'LowAlarm', 'Jacket', 'SightGlass', 'ShowMixer', 'MixerRun', 'MixerSpeed', 'Angle'], 'ProcessHMI.Tank_Emulsion': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Level', 'LevelMin', 'LevelMax', 'LiquidColor', 'TankColor', 'HighAlarm', 'LowAlarm', 'Jacket', 'SightGlass', 'ShowMixer', 'MixerRun', 'MixerSpeed', 'Angle'], 'ProcessHMI.Tank_Vertical': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Level', 'LevelMin', 'LevelMax', 'LiquidColor', 'TankColor', 'HighAlarm', 'LowAlarm', 'Jacket', 'SightGlass', 'ShowMixer', 'MixerRun', 'MixerSpeed', 'Angle'], 'ProcessHMI.XV_Pneumatic_2Way': ['OpenFB', 'CloseFB', 'Fault', 'Interlock', 'AutoMode', 'ShowMode', 'Position', 'OpenColor', 'CloseColor', 'MovingColor', 'FaultColor', 'BodyColor', 'Flip'], 'ProcessHMI.XV_Pneumatic_3Way': ['BodyColor', 'RunColor', 'FaultColor', 'Fault', 'Flip', 'LeftOpen', 'RightOpen', 'BottomOpen']}

def schema(properties,required):
    return dict(type='object',properties=properties,required=required,additionalProperties=False)

def tool(widget):
    fields = dict(itemName=TEXT,propertyName=dict(type='string',enum=sorted(PARAMS) if widget else GEOMETRY),
                  tagName=TEXT, inputMin=NUM,inputMax=NUM,outputMin=NUM,outputMax=NUM,
                  threshold=NUM,invert=BOOL)
    if widget:
        fields['widgetType']=dict(type='string',enum=sorted(MODELS))
    if not widget:
        fields['value'] = dict(type=['integer','boolean'])
    common = dict(hmiName=TEXT,screenName=TEXT,dryRun=dict(type='boolean',default=True),
                  cycle=dict(type='string',enum=CYCLES,default='T500ms'),
                  bindings=dict(type='array',minItems=1,maxItems=50,
                                items=schema(fields,['itemName','propertyName']+(['tagName','widgetType'] if widget else []))))
    required=['hmiName','screenName','bindings']
    if widget:
        common['statusItem']=dict(type='string',pattern='^PHLayout_[A-Za-z0-9_]+$')
        common['createStatusAt']=schema(dict(left=dict(type='integer',minimum=0),top=dict(type='integer',minimum=0)),['left','top'])
        required.append('statusItem')
    desc = ('ProcessHMI V1.0 SVG parameter bindings via Screen.Items(...).Properties. '
            'Use a dedicated PHLayout_* text box, or create it once with createStatusAt (200x32). Replaces its Text script with ALL bindings. '
            'Verify target parameter names in the widget manifest. Runtime support must be tested.'
            if widget else
            'Batch screen geometry and visibility. Each row uses either static value or tagName. '
            'Dynamic rows replace the selected property script. Static writes do not remove existing dynamics.')
    return dict(name=WIDGET if widget else LAYOUT,description=desc+
                ' Numeric ranges require all four bounds and clamp input. Boolean uses threshold (default 1) and optional invert. '
                'Defaults to server dryRun. Explicit dryRun:false writes to the bound project without saving.',
                inputSchema=schema(common,required))

def fields(d,allowed,required):
    if not isinstance(d,dict) or set(d)-set(allowed) or not set(required)<=set(d):
        raise ValueError('Missing or unsupported fields: '+str(required))

def name(v):
    if not isinstance(v,str) or not v.strip() or len(v)>128 or any(ord(c)<32 for c in v):
        raise ValueError('Invalid HMI name')
    return v

def number(v):
    if type(v) not in (int,float) or not math.isfinite(v) or abs(v)>1e12:
        raise ValueError('Invalid numeric bound')
    return str(v)

def translate(toolname,a):
    widget=toolname==WIDGET
    spec=tool(widget)['inputSchema']
    fields(a,spec['properties'],spec['required'])
    dry=a.get('dryRun',True)
    rows=a['bindings']
    cycle=a.get('cycle','T500ms')
    if type(dry)!=bool or cycle not in CYCLES or type(rows)!=list or not 1<=len(rows)<=50:
        raise ValueError('Invalid dryRun, cycle or binding count')
    base=dict(hmiName=name(a['hmiName']),screenName=name(a['screenName']))
    ops=[]; body=[]; seen=set()
    row=spec['properties']['bindings']['items']
    for i,b in enumerate(rows):
        fields(b,row['properties'],row['required'])
        item=name(b['itemName']); key=name(b['propertyName'])
        pair=(item.casefold(),key.casefold())
        if pair in seen or key not in row['properties']['propertyName']['enum']:
            raise ValueError('Duplicate or unsupported binding '+str(pair))
        if widget and key not in MODELS.get(name(b['widgetType']),[]):
            raise ValueError('Property not declared on the specified ProcessHMI widget')
        seen.add(pair)
        boolean=key=='Visible' or (widget and PARAMS[key]=='boolean')
        op=dict(base,operationId='layout'+str(i),itemName=item,propertyName=key)
        lower=1 if key in ('Width','Height') else 0
        if 'value' in b:
            v=b['value']
            if len(b)!=3 or (type(v)!=bool if boolean else type(v)!=int or not lower<=v<=32767):
                raise ValueError('Static value conflicts with a binding or has invalid type/range')
            ops.append(dict(op,operation='set_screen_item_property',value=str(v)))
            continue
        tag=json.dumps(name(b.get('tagName')))
        read='Number(Tags('+tag+').Read())'
        bounds=['inputMin','inputMax','outputMin','outputMax']
        if boolean:
            if any(k in b for k in bounds) or type(b.get('invert',False))!=bool:
                raise ValueError('Invalid boolean options')
            val='(x>='+number(b.get('threshold',1))+')'
            if b.get('invert'):val='!'+val
        else:
            if 'threshold' in b or 'invert' in b:raise ValueError('Expected numeric options')
            val='x'
            if any(k in b for k in bounds):
                if not all(k in b for k in bounds) or (widget and PARAMS[key]=='HmiColor'):
                    raise ValueError('Use all four bounds for numeric properties only')
                lo,hi,u,v=[number(b[k]) for k in bounds]
                if b['inputMin']>=b['inputMax']:raise ValueError('inputMin must be below inputMax')
                val=f'({u})+Math.min(1,Math.max(0,(x-({lo}))/(({hi})-({lo}))))*(({v})-({u}))'
            if not widget:val=f'Math.min(32767,Math.max({lower},Math.round({val})))'
            elif PARAMS[key]=='HmiColor':val='(x>>>0)'
        if widget:
            body.append('try{const x='+read+';if(!Number.isFinite(x)){bad++;}else{const p=Screen.Items('+
                        json.dumps(item)+').Properties;const k='+json.dumps(key)+';const y='+val+
                        ';if(typeof p[k]==="undefined"){bad++;}else if(p[k]!==y){p[k]=y;}}}catch(e){bad++;}')
        else:
            code='const x='+read+';return Number.isFinite(x)?('+val+'):'+('false' if boolean else str(lower))+';'
            ops.append(dict(op,operation='set_dynamization_script',triggerType=cycle,scriptCode=code))
    if widget:
        import re
        carrier=name(a['statusItem'])
        if not re.fullmatch('PHLayout_[A-Za-z0-9_]+',carrier) or any(p[0]==carrier.casefold() for p in seen):
            raise ValueError('Use a dedicated PHLayout_* text box')
        if 'createStatusAt' in a:
            pos=a['createStatusAt']
            fields(pos,['left','top'],['left','top'])
            if any(type(v)!=int or not 0<=v<=32767 for v in pos.values()):
                raise ValueError('Invalid status position')
            ops.append(dict(base,operationId='createLayoutStatus',operation='create_screen_item',
                            itemName=carrier,itemType='HmiTextBox',width=200,height=32,**pos))
        code='let bad=0;'+''.join(body)+'return bad?"Binding errors: "+bad:"Bindings OK";'
        ops.append(dict(base,operationId='widgetLayout',operation='set_dynamization_script',triggerType=cycle,
                        itemName=carrier,propertyName='Text',scriptCode=code))
    return dict(name='hmi_write',arguments=dict(dryRun=dry,operations=ops))

CREATE='hmi_create_widget'

def create_tool():
    props=dict(hmiName=TEXT,screenName=TEXT,itemName=TEXT,widgetType=dict(type='string',enum=sorted(MODELS)),
               dryRun=dict(type='boolean',default=True))
    for key in ['left','top','width','height']:
        props[key]=dict(type='integer',minimum=1 if key in ('width','height') else 0,maximum=32767)
    return dict(name=CREATE,description='Place one imported ProcessHMI V1.0 dynamic SVG on an existing Unified screen. Default preview. dryRun:false writes via hmi_write without saving.',
                inputSchema=schema(props,[k for k in props if k!='dryRun']))

def create_widget(a):
    spec=create_tool()['inputSchema']
    fields(a,spec['properties'],spec['required'])
    dry=a.get('dryRun',True)
    if type(dry)!=bool or name(a['widgetType']) not in MODELS:
        raise ValueError('Invalid preview flag or widget type')
    op=dict(operationId='placeWidget',operation='create_screen_item',itemType='HmiCustomWidgetContainer',
            containedTypeValue=a['widgetType'])
    for key in ['hmiName','screenName','itemName']:op[key]=name(a[key])
    for key in ['left','top','width','height']:
        if type(a[key])!=int or not spec['properties'][key]['minimum']<=a[key]<=32767:
            raise ValueError('Invalid geometry: '+key)
        op[key]=a[key]
    return dict(name='hmi_write',arguments=dict(operations=[op],dryRun=dry))

class Adapter:
    def __init__(self):
        self.pending=set()
        self.lock=threading.Lock()
    def request(self,line):
        try:q=json.loads(line)
        except (ValueError,UnicodeError):return line
        if not isinstance(q,dict):return line
        if q.get('method')=='tools/list' and type(q.get('id')) in (int,str):
            self.pending.add(q['id'])
        p=q.get('params')
        if q.get('method')=='tools/call' and isinstance(p,dict) and p.get('name') in (LAYOUT,WIDGET,CREATE):
            p.update(create_widget(p.get('arguments')) if p['name']==CREATE else translate(p['name'],p.get('arguments')))
            return json.dumps(q).encode()+b'\n'
        return line
    def response(self,line):
        try:q=json.loads(line)
        except (ValueError,UnicodeError):return line
        if not isinstance(q,dict) or 'method' in q or q.get('id') not in self.pending:return line
        self.pending.discard(q['id'])
        ts=(q.get('result') or {}).get('tools',[])
        names={t['name'] for t in ts}
        if 'hmi_write' not in names:return line
        write=next(t for t in ts if t['name']=='hmi_write')
        if CREATE not in names and 'containedTypeValue' in json.dumps(write.get('inputSchema',{})):
            ts.append(create_tool())
        ts.extend(t for t in (tool(False),tool(True)) if t['name'] not in names)
        return json.dumps(q).encode()


import sys
import threading
import time
import uuid
from pathlib import Path


def run(root):
    adapter = Adapter()
    def emit(data):
        with adapter.lock:
            sys.stdout.buffer.write(data.rstrip(b"\r\n") + b"\n")
            sys.stdout.buffer.flush()
    session = root / uuid.uuid4().hex
    session.mkdir(parents=True)
    heartbeat = session / "host.live"
    heartbeat.touch()
    finished = threading.Event()

    def send():
        with os.fdopen(os.dup(sys.stdin.fileno()), "rb") as source:
            index = 0
            for line in source:
                try:
                    line = adapter.request(line)
                except (TypeError, ValueError, OverflowError) as ex:
                    req = json.loads(line)
                    if "id" in req:
                        emit(json.dumps({"jsonrpc":"2.0","id":req["id"],"error":{"code":-32602,"message":str(ex)}}).encode())
                    continue
                temp = session / "input.tmp"
                temp.write_bytes(line)
                os.replace(temp, session / f"in-{index}")
                index += 1
        (session / "eof").touch()

    threading.Thread(target=send, daemon=True).start()
    index = 0
    last_touch = 0
    started = time.monotonic()
    while not finished.wait(0.04):
        if time.monotonic() - last_touch > 5:
            heartbeat.touch()
            last_touch = time.monotonic()
        output = session / f"out-{index}"
        if output.exists():
            try:
                message = output.read_bytes()
            except PermissionError:
                # VMware can expose the renamed file before releasing its handle.
                continue
            emit(adapter.response(message))
            try:
                output.unlink()
            except PermissionError:
                pass
            index += 1
        elif (session / "closed").exists():
            return
        elif not (session / "ready").exists() and time.monotonic() - started > 30:
            raise SystemExit("Win10-V21 MCP relay is offline")


if __name__ == "__main__":
    run(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "sessions")
