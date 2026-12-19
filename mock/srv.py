import json,http.server
state={"on":True,"bri":64,"ps":-1,"seg":[{"id":0,"fx":3,"sx":128,"ix":128,"n":""}]}
info={"ver":"0.15.0","name":"WLED-Gledopto","leds":{"count":586,"pwr":850,"maxpwr":4500},"wifi":{"signal":82}}
effects=["Solid","Blink","Breathe","Wipe","Rainbow","Twinkle","Fairy","Sparkle","Plasma","Scrolling Text","Image","Twinklefox","Fireworks"]
presets={"0":{},"1":{"n":"Christmas tree"},"2":{"n":"Snowfall"}}
class H(http.server.SimpleHTTPRequestHandler):
    def _j(self,o):
        b=json.dumps(o).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.path=='/json':return self._j({"state":state,"info":info,"effects":effects})
        if self.path=='/json/state':return self._j(state)
        if self.path=='/json/info':return self._j(info)
        if self.path=='/json/cfg':return self._j(globals().get('CFGD',{'if':{'ntp':{'en':True,'lt':0,'ln':0}},'timers':{'ins':[]}}))
        if self.path=='/presets.json':
            import os,json as J
            if os.path.exists('/tmp/mock/presets.json'):
                globals()['presets']=J.load(open('/tmp/mock/presets.json'))  # reload_presets
            return self._j(presets)
        return super().do_GET()
    def do_POST(self):
        if self.path=='/json/cfg':
            import json as J
            l=int(self.headers['Content-Length']);o=J.loads(self.rfile.read(l));globals()['CFGD']=o;open('/tmp/mock/cfgpost.json','w').write(J.dumps(o,indent=1));return self._j({'success':True})
        if self.path=='/upload':
            from email.parser import BytesParser
            from email.policy import default
            l=int(self.headers['Content-Length']);body=self.rfile.read(l)
            msg=BytesParser(policy=default).parsebytes(b'Content-Type: '+self.headers['Content-Type'].encode()+b'\r\n\r\n'+body)
            for part in msg.iter_parts():
                fn=part.get_filename();open('/tmp/mock/'+fn.lstrip('/'),'wb').write(part.get_payload(decode=True))
            self.send_response(200);self.end_headers();self.wfile.write(b'ok');return
        l=int(self.headers['Content-Length']);o=json.loads(self.rfile.read(l))
        for k in ('on','bri','ps'):
            if k in o: state[k]=o[k]
        if 'seg' in o: state['seg'][0].update({k:v for k,v in o['seg'][0].items() if k!='id'})
        if 'pdel' in o: presets.pop(str(o['pdel']),None)
        if 'psave' in o:
            import os
            if os.path.exists('/tmp/mock/presets.json'): os.remove('/tmp/mock/presets.json')
        if 'psave' in o: presets[str(o['psave'])]={"n":o.get('n'),**({"playlist":o['playlist']} if 'playlist' in o else {})}
        return self._j(state)
    def log_message(self,*a):pass
http.server.ThreadingHTTPServer(('127.0.0.1',8765),H).serve_forever()
