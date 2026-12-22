using System;
using System.Text;
using System.Threading;
using System.IO;
using System.Linq;
using System.Diagnostics;

namespace Moon {
public static class Checks {
    public static void Check(bool yes,string label){
        if(!yes)throw new Exception("Failed: "+label);
    }
    public static void Run(string task,string dir){
        Journal.Folder=dir;
        Directory.CreateDirectory(dir);
        string report=Path.Combine(dir,task+".txt");
        try{
            var log=new StringBuilder();
            if(task=="learn"){
                var j=new Journal();
                bool saved;var s="我叫星禾，我喜欢桂花乌龙。";
                var a=j.Learn(s,out saved);
                Check(j.Name=="星禾"&&saved&&a!=null&&j.Notes.Count==2,"learn");
                j.Add("user",s);j.Add("assistant",a);
                j.Learn("记住，我家有一只叫棉花的猫。",out saved);
                Check(saved&&j.Notes.Count==3,"pin");
                j.Write();
                Check(!Encoding.UTF8.GetString(File.ReadAllBytes(Journal.FileName)).Contains("星禾"),"encrypted");
                log.AppendLine("已加密写入 3 条记忆和 2 条消息");
            }else if(task=="recall"){
                var j=Journal.Read(); bool l;
                Check(j.History.Count==2 && j.Notes.Count==3,"restart");
                string s=j.Learn("你还记得我叫什么名字吗？",out l);
                Check(!l&&s!=null&&s.Contains("星禾"),"name");
                log.AppendLine(s);
                s=j.Learn("我喜欢什么？",out l);
                Check(s.Contains("桂花乌龙")&&!l,"likes");
                log.AppendLine(s);
                s=j.Learn("我家的猫叫什么？",out l);
                Check(s!=null&&s.Contains("棉花")&&!l,"fact");
                log.AppendLine(s);
                Check(!j.Prompt("你穿着什么，手边有什么？").Any(m=>m.content.Contains("棉花")),"identity");
                j.Forget(j.Notes.Find(n=>n.Key=="喜欢"));
                Check(!j.Prompt("好").Any(m=>m.content.Contains("桂花乌龙")),"forget");
                j.Learn("以后叫我小松吧",out l);Check(l&&j.Name=="小松","rename");
                j.Learn("我叫你来帮我想个名字",out l);Check(!l&&j.Name=="小松","guard");
                j.Auto=false;j.Learn("我喜欢音乐",out l);Check(!l,"auto off");
                j.ClearHistory();j.Notes.Clear();j.Write();
                Check(Journal.Read().Notes.Count==0&&Journal.Read().History.Count==0,"reset");
                log.AppendLine("已验证改名、关闭自动记忆、删除后不再送入模型、清空后再读取");
            }else if(task=="chat"){
                var j=Journal.Read();
                using(var e=new Engine()){
                    foreach(string s in new[]{"你的名字是什么？给我讲一个关于月亮的小故事。","我家那只猫叫什么？我喜欢喝什么？","今天有点累，陪我聊聊吧。"}){
                        var watch=Stopwatch.StartNew();int count=0;
                        string a=e.Answer(j.Prompt(s),x=>count++,CancellationToken.None);
                        Check(count>0 && a.Length>2 && !a.Contains("<think>"),"inference");
                        log.AppendLine(s+"\n"+a+"\n"+watch.ElapsedMilliseconds+" ms, "+count+" chunks");j.Add("user",s);j.Add("assistant",a);
                    }
                    e.Stop(); Check(!e.Loaded,"release");
                }
            }else Dragon.Sheet(dir);
            log.AppendLine("PASS");File.WriteAllText(report,log.ToString());
        }catch(Exception ex){File.WriteAllText(report,ex.ToString());Environment.ExitCode=1;}
    }
}
}

