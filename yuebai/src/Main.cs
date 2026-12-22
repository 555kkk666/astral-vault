using System;
using System.IO;
using System.Diagnostics;
using System.Threading;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Controls;
using System.Windows.Threading;
using F=System.Windows.Forms;
using System.Windows.Interop;

namespace Moon {
public partial class Desk {
    Journal j;
    Window stage,tip;
    Dragon pet;
    TextBlock hint;
    F.NotifyIcon tray;
    DispatcherTimer timer;
    Stopwatch clock=Stopwatch.StartNew();
    double started,expires,hideAt,autoAt,blinkTick;
    bool dragging,moved,writeWarning,testing;
    Point grabbed,origin;
    string pose="idle",testDir;
    Random rand=new Random();
    EventWaitHandle wake;
    static readonly string MutexName=@"Local\YuebaiDragon_86ac8f3f";
    [STAThread] public static void Main(string[] args){
        if(args.Length==2 && (args[0]=="sheet"||args[0]=="learn"||args[0]=="recall"||args[0]=="chat")){
            Checks.Run(args[0],args[1]);return;
        }
        bool test=args.Length==2 && args[0]=="testui";
        if(test){Journal.Folder=args[1];Directory.CreateDirectory(args[1]);}
        using(var signal=new EventWaitHandle(false,EventResetMode.AutoReset,test?null:MutexName+"_show")){
            bool first;
            using(var guard=new Mutex(true,test?null:MutexName,out first)){
                if(!first){signal.Set();return;}
                var app=new Application{ShutdownMode=ShutdownMode.OnExplicitShutdown};
                var desk=new Desk{testing=test,testDir=test?args[1]:null,wake=signal};
                try{
                    desk.j=Journal.Read();
                    desk.Open();
                    app.DispatcherUnhandledException+=delegate(object s,DispatcherUnhandledExceptionEventArgs e){
                        if(test)File.WriteAllText(Path.Combine(args[1],"crash.log"),e.Exception.ToString());
                        e.Handled=true;desk.Exit();
                        if(!test)MessageBox.Show("月白遇到了错误，请重新启动。\n"+e.Exception.Message,"月白");
                    };
                    app.Run();
                }catch(Exception ex){
                    if(test){File.WriteAllText(Path.Combine(args[1],"crash.log"),ex.ToString());Environment.ExitCode=1;}
                    else MessageBox.Show("月白无法启动，原有记录会保留。\n"+ex.Message,"月白");
                }finally{
                    desk.model.Dispose();
                    if(desk.tray!=null){desk.tray.Visible=false;desk.tray.Dispose();}
                    guard.ReleaseMutex();
                }
            }
        }
    }
    void Open(){
        stage=FloatWindow("月白 · 白龙娘");
        stage.Topmost=j.OnTop;stage.ShowActivated=false;
        pet=new Dragon{Tall=j.Tall,Cursor=Cursors.Hand};
        stage.Content=pet;stage.Left=0;stage.Top=0;ResizePet(false);
        new WindowInteropHelper(stage).EnsureHandle();
        var work=SystemParameters.WorkArea;
        stage.Left=work.Right-stage.Width-13;stage.Top=work.Bottom-stage.Height-4;
        if(j.Left>-45000){stage.Left=j.Left;stage.Top=j.Top;}
        KeepInside();
        stage.MouseLeftButtonDown+=Down;stage.MouseMove+=Drag;stage.MouseLeftButtonUp+=Up;
        stage.MouseRightButtonUp+=delegate{Menu();};
        stage.MouseWheel+=delegate(object o,MouseWheelEventArgs e){ResizeBy(e.Delta>0?20:-20);};
        stage.Closing+=delegate(object o,System.ComponentModel.CancelEventArgs e){if(!closing){e.Cancel=true;stage.Dispatcher.BeginInvoke(new Action(Exit));}};
        tip=FloatWindow("月白 · 提示");tip.Topmost=j.OnTop;tip.SizeToContent=SizeToContent.WidthAndHeight;tip.ShowActivated=false;
        hint=Label("",13,Ink);hint.MaxWidth=227;
        var wrap=Box(hint,"FFFDFEFF",16,T(15,9,15,9));wrap.BorderBrush=B("DED1F4");wrap.BorderThickness=new Thickness(1);
        tip.Content=wrap;tip.Cursor=Cursors.Hand;tip.MouseLeftButtonDown+=delegate{OpenPanel(false);};
        Build();
        if(!testing){
            tray=new F.NotifyIcon{Icon=System.Drawing.Icon.ExtractAssociatedIcon(Process.GetCurrentProcess().MainModule.FileName),Text="月白 · 左键聊天，右键菜单",Visible=true};
            var context=new F.ContextMenuStrip();
            context.Items.Add("打开聊天",null,(s,e)=>OpenPanel(false));
            context.Items.Add("记忆簿",null,(s,e)=>OpenPanel(true));
            context.Items.Add("显示 / 隐藏月白",null,(s,e)=>Toggle());
            context.Items.Add("切换形态",null,(s,e)=>SwitchSkin());
            context.Items.Add("回到右下角",null,(s,e)=>ResetLocation());
            context.Items.Add(new F.ToolStripSeparator());
            context.Items.Add("退出月白",null,(s,e)=>Exit());
            tray.ContextMenuStrip=context;
            tray.MouseClick+=delegate(object sender,F.MouseEventArgs e){if(e.Button==F.MouseButtons.Left)OpenPanel(false);};
        }
        timer=new DispatcherTimer(DispatcherPriority.Background){Interval=TimeSpan.FromMilliseconds(42)};
        timer.Tick+=Tick;timer.Start();
        stage.Show();
        if(testing)stage.Dispatcher.BeginInvoke(new Action(TestUI));
        else{
            Play("wave",2.1);
            Hint(j.History.Count==0?"点我聊天，右键可以换装。":(j.Name==""?"我回来啦。":j.Name+"，我回来啦。"),6);
        }
    }
    Rect Area(){
        if(PresentationSource.FromVisual(stage)==null)return SystemParameters.WorkArea;
        var p=stage.PointToScreen(new Point(stage.Width*.5,stage.Height*.5));
        var w=F.Screen.FromPoint(new System.Drawing.Point((int)p.X,(int)p.Y)).WorkingArea;
        var mat=PresentationSource.FromVisual(stage).CompositionTarget.TransformFromDevice;
        return new Rect(mat.Transform(new Point(w.Left,w.Top)),mat.Transform(new Point(w.Right,w.Bottom)));
    }
    static double Clamp(double x,double min,double max){return Math.Max(min,Math.Min(max,x));}
    void KeepInside(){
        var a=Area();stage.Left=Clamp(stage.Left,a.Left,a.Right-stage.Width);stage.Top=Clamp(stage.Top,a.Top,a.Bottom-stage.Height);
    }
    void ResizePet(bool anchor){
        double x=stage.Left+stage.Width*.5,y=stage.Top+stage.Height;
        j.Size=(int)Clamp(j.Size,165,490);
        stage.Width=j.Tall?Math.Round(j.Size*.814):j.Size;
        stage.Height=j.Tall?Math.Round(stage.Width*1679.0/937):j.Size;
        if(anchor){stage.Left=x-stage.Width*.5;stage.Top=y-stage.Height;KeepInside();Persist();if(panel.IsVisible)PlacePanel();}
    }
    void ResizeBy(int amount){j.Size+=amount;ResizePet(true);}
    void ResetLocation(){
        var a=SystemParameters.WorkArea;
        stage.Left=a.Right-stage.Width-12;stage.Top=a.Bottom-stage.Height-5;stage.Show();if(panel.IsVisible)PlacePanel();Persist();
    }
    void SwitchSkin(){
        j.Tall=!j.Tall;pet.Tall=j.Tall;pet.Sleep=false;
        ResizePet(true);pet.InvalidateVisual();
        avatar.Source=Dragon.Portrait(130,j.Tall);
        if(hero!=null)Fill();
        Play("wave",1.9);Actions();Status();
        if(!panel.IsVisible)Hint(j.Tall?"小云朵也来啦。":"书里藏着一片星空哦。",3);
    }
    void Persist(){
        j.Left=stage.Left;j.Top=stage.Top;
        try{j.Write();}
        catch{if(!writeWarning){writeWarning=true;MessageBox.Show("本地记录写入失败，请检查存储空间或目录权限。本次改动可能无法保留。","月白");}}
    }
    void PlacePanel(){
        var a=Area();
        double left=stage.Left-panel.Width+18;
        if(left<a.Left && stage.Left+stage.Width+panel.Width-18<a.Right)left=stage.Left+stage.Width-18;
        panel.Left=Clamp(left,a.Left,a.Right-panel.Width);
        panel.Top=Clamp(stage.Top+stage.Height-panel.Height+1,a.Top,a.Bottom-panel.Height);
    }
    void OpenPanel(bool memoryView){
        if(!stage.IsVisible)stage.Show();tip.Hide();KeepInside();
        if(!panel.IsVisible){PlacePanel();panel.Show();}
        ShowMemory(memoryView);panel.Activate();if(!memoryView){input.Focus();Bottom();}
    }
    void HidePanel(){panel.Hide();tip.Hide();}
    void Toggle(){
        if(stage.IsVisible){HidePanel();stage.Hide();}
        else {KeepInside();stage.Show();Play("wave",2);}
    }
    void Hint(string words,double seconds){
        if(!stage.IsVisible)return;
        hint.Text=words;tip.Show();tip.UpdateLayout();var a=Area();
        tip.Left=Clamp(stage.Left+(stage.Width-tip.ActualWidth)/2,a.Left,a.Right-tip.ActualWidth);
        tip.Top=Clamp(stage.Top+stage.Height*.055-tip.ActualHeight,a.Top,a.Bottom-tip.ActualHeight);
        hideAt=clock.Elapsed.TotalSeconds+seconds;
    }
    void Down(object o,MouseButtonEventArgs e){
        if(e.ChangedButton!=MouseButton.Left)return;
        grabbed=stage.PointToScreen(e.GetPosition(stage));origin=new Point(stage.Left,stage.Top);
        moved=false;dragging=true;stage.CaptureMouse();tip.Hide();
    }
    void Drag(object o,MouseEventArgs e){
        if(!dragging)return;
        if(e.LeftButton!=MouseButtonState.Pressed){dragging=false;stage.ReleaseMouseCapture();return;}
        var delta=stage.PointToScreen(e.GetPosition(stage))-grabbed;
        if(!moved&&delta.Length<5)return;
        moved=true;
        delta=PresentationSource.FromVisual(stage).CompositionTarget.TransformFromDevice.Transform(delta);
        stage.Left=origin.X+delta.X;stage.Top=origin.Y+delta.Y;
    }
    void Up(object o,MouseButtonEventArgs e){
        if(!dragging)return;
        dragging=false;stage.ReleaseMouseCapture();
        if(moved){KeepInside();Persist();if(panel.IsVisible)PlacePanel();return;}
        if(pet.Sleep){pet.Sleep=false;Actions();Status();}
        if(!busy)Play("pat",1.3);
        if(panel.IsVisible)HidePanel();else OpenPanel(false);
    }
    void Play(string which,double time){
        pose=which;started=clock.Elapsed.TotalSeconds;expires=started+time;autoAt=expires+rand.Next(22,42);
    }
    void Interact(string what){
        if(what=="sleep"){pet.Sleep=!pet.Sleep;Play(pet.Sleep?"idle":"wave",2);if(!panel.IsVisible)Hint(pet.Sleep?"晚安，做个好梦。":"我醒啦。",3);}
        else{
            pet.Sleep=false;Play(what,what=="magic"?2.25:what=="pat"?2.1:2.3);
            if(what=="pat")Hint(j.Tall?"嗯……让我再靠近一点。":"摸摸头，魔力恢复啦。",2);
        }
        Actions();Status();
    }
    void Tick(object sender,EventArgs e){
        if(closing)return;
        double t=clock.Elapsed.TotalSeconds;
        if(t>blinkTick){
            blinkTick=t+.28;
            if(wake.WaitOne(0))OpenPanel(false);
            if(!busy && (DateTime.UtcNow-used).TotalSeconds>180 && model.Loaded)model.Stop();
            if(t>hideAt&&tip.IsVisible)tip.Hide();
        }
        if(!stage.IsVisible){timer.Interval=TimeSpan.FromMilliseconds(220);return;}
        if(t>=expires)pose="idle";
        if(t>autoAt&&!busy&&!pet.Sleep&&!dragging&&!panel.IsVisible)Play(rand.Next(4)==0?"magic":"wave",2.25);
        bool active=pose!="idle"||dragging||busy;
        double interval=active?35:pet.Sleep?85:57;
        if(timer.Interval.TotalMilliseconds!=interval)timer.Interval=TimeSpan.FromMilliseconds(interval);
        var pointer=F.Cursor.Position;
        Point point=stage.PointFromScreen(new Point(pointer.X,pointer.Y));
        pet.XLook+=(Clamp((point.X-stage.Width*.5)/230,-1,1)-pet.XLook)*.14;
        pet.YLook+=(Clamp((point.Y-stage.Height*.34)/260,-1,1)-pet.YLook)*.14;
        pet.Clock=t;pet.Age=t-started;pet.Pose=dragging&&moved?"drag":pose;pet.InvalidateVisual();
        if(hero!=null&&panel.IsVisible&&!mem){hero.Clock=t;hero.Pose=pet.Pose;hero.Sleep=pet.Sleep;hero.Age=pet.Age;hero.InvalidateVisual();}
    }
    MenuItem Item(ContextMenu cm,string label,Action action,bool check=false){
        var item=new MenuItem{Header=label,IsChecked=check,Padding=T(9,6,12,6)};
        item.Click+=delegate{action();};cm.Items.Add(item);return item;
    }
    void Menu(){
        var menu=new ContextMenu{FontFamily=stage.FontFamily,FontSize=13,Foreground=B(Ink),Background=B("FEFCFF")};
        Item(menu,"和月白聊天",()=>OpenPanel(false));Item(menu,"记忆簿",()=>OpenPanel(true));
        menu.Items.Add(new Separator());
        Item(menu,j.Tall?"换成星月魔法书":"换成白裙原型",SwitchSkin);
        Item(menu,"摸摸头",()=>Interact("pat"));Item(menu,"星光魔法",()=>Interact("magic"));
        Item(menu,pet.Sleep?"唤醒":"打个盹",()=>Interact("sleep"));
        menu.Items.Add(new Separator());
        Item(menu,"放大   滚轮向上",()=>ResizeBy(35));Item(menu,"缩小   滚轮向下",()=>ResizeBy(-35));
        Item(menu,"始终置顶",()=>{stage.Topmost=panel.Topmost=tip.Topmost=j.OnTop=!j.OnTop;Persist();},j.OnTop);
        Item(menu,"隐藏到托盘",Toggle);Item(menu,"退出月白",Exit);
        menu.PlacementTarget=stage;menu.Placement=System.Windows.Controls.Primitives.PlacementMode.MousePoint;menu.IsOpen=true;
    }
    void Exit(){
        if(closing)return;closing=true;if(timer!=null)timer.Stop();if(cancel!=null)cancel.Cancel();
        if(!testing&&stage!=null)Persist();
        model.Dispose();Application.Current.Shutdown();
    }
}
}

