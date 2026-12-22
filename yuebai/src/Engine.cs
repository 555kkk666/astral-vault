using System;
using System.IO;
using System.Text;
using System.Diagnostics;
using System.Net;
using System.Net.Sockets;
using System.Runtime.InteropServices;
using System.Threading;
using System.Collections.Generic;
using System.Web.Script.Serialization;

namespace Moon {
public sealed class Engine : IDisposable {
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode)]static extern IntPtr CreateJobObject(IntPtr attr,string name);
    [DllImport("kernel32.dll")]static extern bool SetInformationJobObject(IntPtr job,int info,IntPtr data,uint len);
    [DllImport("kernel32.dll")]static extern bool AssignProcessToJobObject(IntPtr job,IntPtr process);
    [DllImport("kernel32.dll")]static extern bool CloseHandle(IntPtr handle);
    readonly object sync=new object();
    Process proc;
    string url, key;
    IntPtr job;
    bool closed;
    public bool Loaded{get{lock(sync)return proc!=null&&!proc.HasExited;}}
    void KeepChild(){
        // JOBOBJECT_EXTENDED_LIMIT_INFORMATION for Windows x64. KILL_ON_JOB_CLOSE.
        job=CreateJobObject(IntPtr.Zero,null);
        if(job==IntPtr.Zero)return;
        IntPtr ptr=Marshal.AllocHGlobal(144);
        try{
            Marshal.Copy(new byte[144],0,ptr,144);Marshal.WriteInt32(ptr,16,0x2000);
            if(SetInformationJobObject(job,9,ptr,144))AssignProcessToJobObject(job,proc.Handle);
        }finally{Marshal.FreeHGlobal(ptr);}
    }
    void Launch(){
        lock(sync){
            if(closed)throw new OperationCanceledException();
            if(Loaded)return;
            Stop();
            string dir=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"engine");
            string file=Path.Combine(dir,"llama-server.exe");
            var model=new FileInfo(Path.Combine(dir,"Qwen3-1.7B-Q8_0.gguf"));
            if(!File.Exists(file)||!model.Exists || model.Length!=1834426016)throw new FileNotFoundException("模型文件不完整");
            int port;
            var listener=new TcpListener(IPAddress.Loopback,0);
            try{listener.Start();port=((IPEndPoint)listener.LocalEndpoint).Port;}finally{listener.Stop();}
            url="http://127.0.0.1:"+port;
            key=Guid.NewGuid().ToString("N");
            var start=new ProcessStartInfo(file,"-m "+model.Name+" --alias yuebai --host 127.0.0.1 --port "+port+
                " --offline --no-webui --no-slots -ngl 0 -c 6144 -np 1 -t 6 -tb 8 --poll 0 --cache-ram 0 --reasoning off --no-warmup --log-disable"){
                WorkingDirectory=dir,CreateNoWindow=true,UseShellExecute=false,WindowStyle=ProcessWindowStyle.Hidden
            };
            foreach(string k in new List<string>(GetVariables(start))){
                if(k.StartsWith("LLAMA_",StringComparison.OrdinalIgnoreCase)||k.StartsWith("GGML_",StringComparison.OrdinalIgnoreCase))start.EnvironmentVariables.Remove(k);
            }
            start.EnvironmentVariables["LLAMA_API_KEY"]=key;
            proc=Process.Start(start);KeepChild();
            try{proc.PriorityClass=ProcessPriorityClass.BelowNormal;}catch{}
        }
    }
    static IEnumerable<string> GetVariables(ProcessStartInfo start){
        foreach(string name in start.EnvironmentVariables.Keys)yield return name;
    }
    HttpWebRequest Request(string path,int timeout){
        var r=(HttpWebRequest)WebRequest.Create(url+path);r.Proxy=null;r.AllowAutoRedirect=false;
        r.Headers["Authorization"]="Bearer "+key;r.Timeout=timeout;r.ReadWriteTimeout=timeout;
        r.KeepAlive=false;r.ServicePoint.Expect100Continue=false;
        return r;
    }
    public string Answer(List<Message> messages, Action<string> show,CancellationToken token){
        token.ThrowIfCancellationRequested();
        Launch();
        var clock=Stopwatch.StartNew();
        while(true){
            token.ThrowIfCancellationRequested();
            if(!Loaded)throw new IOException("引擎已退出");
            try{using(var test=Request("/health",1200).GetResponse()){break;}}
            catch(WebException ex){if(ex.Response!=null)ex.Response.Dispose();if(clock.Elapsed.TotalSeconds>55)throw;token.WaitHandle.WaitOne(120);}
        }
        var json=new JavaScriptSerializer();
        var bytes=Encoding.UTF8.GetBytes(json.Serialize(new {model="yuebai",messages=messages,stream=true,max_tokens=384,
            temperature=.68,top_p=.84,top_k=20,repeat_penalty=1.09,chat_template_kwargs=new {enable_thinking=false}}));
        var req=Request("/v1/chat/completions",65000);
        req.Method="POST";req.ContentType="application/json; charset=utf-8";req.ContentLength=bytes.Length;
        using(token.Register(()=>req.Abort())){
            using(var body=req.GetRequestStream())body.Write(bytes,0,bytes.Length);
            var sb=new StringBuilder();bool limit=false;
            using(var resp=req.GetResponse())
            using(var stream=new StreamReader(resp.GetResponseStream(),Encoding.UTF8)){
                string line;
                while((line=stream.ReadLine())!=null){
                    token.ThrowIfCancellationRequested();
                    if(!line.StartsWith("data:"))continue;
                    line=line.Substring(5).Trim();
                    if(line=="[DONE]")break;
                    var part=json.Deserialize<Reply>(line);
                    if(part==null||part.choices==null||part.choices.Length==0)continue;
                    var c=part.choices[0];
                    if(c.finish_reason=="length")limit=true;
                    if(c.delta!=null && !string.IsNullOrEmpty(c.delta.content)){
                        sb.Append(c.delta.content);
                        show(sb.ToString().TrimStart());
                    }
                }
            }
            string answer=sb.ToString().Trim();
            if(answer.Length==0)throw new IOException("无回复");
            return answer+(limit?"…":"");
        }
    }
    public class Reply{public Choice[] choices{get;set;}}
    public class Choice{public Message delta{get;set;} public string finish_reason{get;set;}}
    public void Stop(){
        lock(sync){
            if(proc!=null){
                try{if(!proc.HasExited){proc.Kill();proc.WaitForExit(1800);}}catch{}
                proc.Dispose();proc=null;
            }
            if(job!=IntPtr.Zero){CloseHandle(job);job=IntPtr.Zero;}
        }
    }
    public void Dispose(){lock(sync){closed=true;Stop();}}
}
}
