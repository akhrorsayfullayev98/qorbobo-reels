import socket,threading
class C:
    def __init__(s,u): h,p=u.split("//")[1].split(":"); s.s=socket.create_connection((h,int(p))); s.f=s.s.makefile("rb"); s.l=threading.Lock()
    def r(s):
        l=s.f.readline().rstrip(); t,v=l[:1],l[1:]
        if t==b"$": return None if v==b"-1" else s.f.read(int(v)+2)[:-2].decode()
        if t==b":": return int(v)
        if t==b"*": return [s.r() for _ in range(int(v))]
        if t==b"-": raise Exception(v)
        return v.decode()
    def x(s,*a):
        with s.l: s.s.sendall(b"*%d\r\n"%len(a)+b"".join(b"$%d\r\n%s\r\n"%(len(str(i).encode()),str(i).encode()) for i in a)); return s.r()
    def get(s,k): return s.x("GET",k)
    def set(s,k,v,ex=None,nx=False): return s.x("SET",k,v,*(["EX",ex] if ex else []),*(["NX"] if nx else []))
    def sadd(s,*a): return s.x("SADD",*a)
    def srem(s,*a): return s.x("SREM",*a)
    def smembers(s,k): return set(s.x("SMEMBERS",k))
    def delete(s,*a): return s.x("DEL",*a)
    def keys(s,k): return s.x("KEYS",k)
def from_url(u,decode_responses=True): return C(u)
