using System;
using System.IO;
using System.Linq;
using System.Windows;
using System.Windows.Controls;
using System.Threading.Tasks;
namespace Moon {
public partial class Desk {
    void Snap(string name){
        
        panel.UpdateLayout();
        File.WriteAllBytes(Path.Combine(testDir,name+".png"),Dragon.PNG(panel,(int)panel.ActualWidth,(int)panel.ActualHeight,1.5));
    }
    async void TestUI(){
        try{
            j.Notes.Clear();j.ClearHistory();j.Tall=false;pet.Tall=false;Fill();
            OpenPanel(false);
            await Task.Delay(400);
            Snap("welcome");
            await Reply("我叫小鱼，我喜欢芒果布丁");
            await Reply("记住，我家有一只名叫小黑的猫");
            await Reply("你还记得我叫什么吗？");
            Checks.Check(j.Name=="小鱼" && j.Notes.Count==3 && j.History.Last().content.Contains("小鱼"),"name");
            await Task.Delay(150);Snap("conversation");
            ShowMemory(true);await Task.Delay(120);Snap("memory");
            ShowMemory(false);SwitchSkin();Checks.Check(pet.Tall && Journal.Read().Tall,"skin");
            ResizeBy(20);Checks.Check(j.Size==325,"wheel");
            Interact("sleep");Checks.Check(pet.Sleep,"sleep");
            Interact("magic");Checks.Check(!pet.Sleep,"wake");
            var a=Area();
            stage.Left=a.Left;stage.Top=a.Top;PlacePanel();Checks.Check(panel.Left>=a.Left && panel.Top>=a.Top && panel.Left+panel.Width<=a.Right,"bounds");
            ResetLocation();HidePanel();Checks.Check(!panel.IsVisible,"hide");
            Toggle();Checks.Check(!stage.IsVisible,"tray");Toggle();OpenPanel(false);
            await Reply("月白，你好！你穿着什么，手边有什么？");
            Checks.Check(j.History.Last().content.Contains("指尖") && !j.History.Last().content.Contains("布丁"),"outfit");
            var pending=Reply("我今天有点累，可以给我讲个两句话的睡前故事吗？");
            Checks.Check(busy,"model busy");await pending;
            Checks.Check(!busy&&model.Loaded,"model ready");
            await Task.Delay(250);Snap("answer");
            var say=j.History.Last().content;
            var next=Reply("请讲一个长故事");await Task.Delay(200);cancel.Cancel();await next;
            Checks.Check(!busy&&j.History.Last().content.Contains("停止"),"stop");
            model.Stop();Checks.Check(!model.Loaded,"unloaded");
            File.WriteAllText(Path.Combine(testDir,"ui.log"),"PASS\n"+say);
        }catch(Exception e){File.WriteAllText(Path.Combine(testDir,"ui.log"),e.ToString());Environment.ExitCode=1;}
        Exit();
    }
}
}


