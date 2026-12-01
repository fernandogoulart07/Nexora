import json,urllib.request,time
RPCS={'base':['https://base-rpc.publicnode.com','https://mainnet.base.org'],'bsc':['https://bsc-rpc.publicnode.com','https://bsc-dataseed.bnbchain.org'],'eth':['https://ethereum-rpc.publicnode.com']}
TRANSFER='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
_id=[0]
def call(net,method,params,tries=10):
    err=None
    for i in range(tries):
        url=RPCS[net][i%len(RPCS[net])]
        _id[0]+=1
        try:
            req=urllib.request.Request(url,data=json.dumps({'jsonrpc':'2.0','id':_id[0],'method':method,'params':params}).encode(),headers={'content-type':'application/json'})
            r=json.load(urllib.request.urlopen(req,timeout=40))
            if 'error' in r: err=r['error']; 
            else: return r['result']
            m=str(err).lower()
            if 'max results' in m or 'block range' in m or 'range too large' in m: raise RangeError(str(err))
            if 'limit exceeded' in m or 'too many' in m: time.sleep(5+5*i); continue
        except RangeError: raise
        except Exception as e: err=e
        time.sleep(1+i)
    raise Exception(f'{net} {method} {err}')
class RangeError(Exception):pass
def bn(net): return int(call(net,'eth_blockNumber',[]),16)
def block(net,n): return call(net,'eth_getBlockByNumber',[hex(n),False])
def code(net,a,n='latest'): return call(net,'eth_getCode',[a,hex(n) if isinstance(n,int) else n])
def logs(net,addr,fb,tb,topics=None):
    out=[];step=tb-fb+1
    s=fb
    while s<=tb:
        e=min(tb,s+step-1)
        try:
            out+=call(net,'eth_getLogs',[{'address':addr,'fromBlock':hex(s),'toBlock':hex(e),'topics':topics or [TRANSFER]}]);s=e+1
        except (RangeError,Exception) as ex:
            if step<=1: raise
            step=max(1,step//4)
    return out
