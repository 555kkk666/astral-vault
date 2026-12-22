using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Windows;
using System.Windows.Input;
using System.Windows.Controls;
using System.Windows.Media;
using System.Windows.Markup;
using System.Windows.Media.Effects;
using System.Windows.Threading;
using System.Windows.Shapes;
using System.Threading;
using System.Threading.Tasks;
using System.Text.RegularExpressions;
using Shape=System.Windows.Shapes.Path;
using Flow=System.Windows.Controls.Orientation;
namespace Moon {
public partial class Desk {
    const string Ink="332B4F",Muted="736887",Lilac="7560B3",Accent="7055B5";
    static Brush B(string hex){return Dragon.B(hex);}
    static Thickness T(double l=0,double t=0,double r=0,double b=0){return new Thickness(l,t,r,b);}
    static TextBlock Label(string text,double px=14,string color=Ink,bool bold=false){
        return new TextBlock{Text=text,FontSize=px,Foreground=B(color),VerticalAlignment=VerticalAlignment.Center,FontWeight=bold?FontWeights.SemiBold:FontWeights.Normal,TextWrapping=TextWrapping.Wrap};
    }
    static StackPanel Row(){return new StackPanel{Orientation=Flow.Horizontal,VerticalAlignment=VerticalAlignment.Center};}
    static Border Box(UIElement child,string c,double radius,Thickness padding){
        return new Border{Child=child,CornerRadius=new CornerRadius(radius),Padding=padding,Background=B(c)};
    }
    static T At<T>(Panel p,T e,int row=0)where T:UIElement{
        p.Children.Add(e);Grid.SetRow(e,row);return e;
    }
    static Grid Rows(params double[] h){
        var grid=new Grid();
        foreach(double d in h)grid.RowDefinitions.Add(new RowDefinition{Height=d==0?GridLength.Auto:d<0?new GridLength(1,GridUnitType.Star):new GridLength(d)});
        return grid;
    }
    static readonly Dictionary<string,string> marks=new Dictionary<string,string>{
        {"close","M5,5 L19,19 M5,19 L19,5"},
        {"book","M12,6 Q8,3 2,5 L2,19 Q8,17 12,20 Q16,17 22,19 L22,5 Q16,3 12,6 L12,20"},
        {"back","M20,12 L4,12 M11,5 L4,12 L11,19"},
        {"heart","M12,21 C-8,8 7,-2 12,7 C17,-2 32,8 12,21 Z"},
        {"magic","M10,4 Q11,12 19,13 Q11,14 10,22 Q9,14 1,13 Q9,12 10,4 Z M19,2 L19,8 M16,5 L22,5"},
        {"sleep","M13,2 A10,10 0 1 0 22,14 A8,8 0 0 1 13,2Z M19,2 L19,8 M16,5 L22,5"},
        {"sun","M17,12 A5,5 0 1 0 7,12 A5,5 0 1 0 17,12 M12,1 L12,4 M12,20 L12,23 M1,12 L4,12 M20,12 L23,12 M4,4 L6,6 M18,18 L20,20 M4,20 L6,18 M18,6 L20,4"},
        {"send","M12,21 L12,3 M4,11 L12,3 L20,11"},
        {"stop","M6,6 L18,6 18,18 6,18Z"},
        {"plus","M4,12 L20,12 M12,4 L12,20"},
        {"swap","M3,9 Q11,-2 21,9 M21,4 L21,9 16,9 M21,15 Q13,26 3,15 M3,20 L3,15 8,15"},
        {"bin","M3,6 L21,6 M5,6 L6,21 L18,21 L19,6 M9,6 L9,3 L15,3 L15,6 M10,10 L10,17 M14,10 L14,17"}
    };
    static Shape Icon(string mark,double w,string color){
        return new Shape{Data=Geometry.Parse(marks[mark]),Width=w,Height=w,Stretch=Stretch.Uniform,Stroke=B(color),StrokeThickness=w>17?2:1.5,StrokeLineJoin=PenLineJoin.Round,StrokeStartLineCap=PenLineCap.Round,StrokeEndLineCap=PenLineCap.Round,VerticalAlignment=VerticalAlignment.Center,Fill=mark=="stop"?B(color):null};
    }
    static ControlTemplate template;
    static Button Btn(string caption,string icon,Action click,string color=Accent,string bg="FFFFFF",double height=34,double pad=11){
        if(template==null)template=(ControlTemplate)XamlReader.Parse(@"<ControlTemplate xmlns='http://schemas.microsoft.com/winfx/2006/xaml/presentation' xmlns:x='http://schemas.microsoft.com/winfx/2006/xaml' TargetType='Button'><Border x:Name='bd' Background='{TemplateBinding Background}' Padding='{TemplateBinding Padding}' CornerRadius='15' BorderThickness='0'><ContentPresenter HorizontalAlignment='Center' VerticalAlignment='Center'/></Border><ControlTemplate.Triggers><Trigger Property='IsMouseOver' Value='True'><Setter TargetName='bd' Property='Opacity' Value='.73'/></Trigger><Trigger Property='IsPressed' Value='True'><Setter TargetName='bd' Property='Opacity' Value='.52'/></Trigger><Trigger Property='IsEnabled' Value='False'><Setter TargetName='bd' Property='Opacity' Value='.45'/></Trigger></ControlTemplate.Triggers></ControlTemplate>");
        var row=Row();
        if(icon!=null)At(row,Icon(icon,caption.Length==0?16:14,color));
        if(caption.Length>0)At(row,Label(caption,13,color,true)).Margin=T(icon==null?0:6);
        var b=new Button{Content=row,Template=template,Height=height,Background=B(bg),Padding=T(pad,0,pad),Cursor=Cursors.Hand,VerticalAlignment=VerticalAlignment.Center};
        if(caption.Length==0)b.Width=height;
        b.Click+=delegate{click();};
        return b;
    }
    TextBox Input(string hint,int max,Grid host){
        var place=At(host,Label(hint,14,"958AA9"));place.IsHitTestVisible=false;place.Margin=T(2);
        var tb=At(host,new TextBox{FontSize=14.5,Foreground=B(Ink),Background=Brushes.Transparent,CaretBrush=B(Accent),
            VerticalContentAlignment=VerticalAlignment.Center,Padding=T(),MaxLength=max,BorderThickness=T(),TextWrapping=TextWrapping.Wrap,
            AcceptsReturn=true,VerticalAlignment=VerticalAlignment.Center,MaxHeight=78,VerticalScrollBarVisibility=ScrollBarVisibility.Auto});
        tb.TextChanged+=delegate{place.Visibility=tb.Text.Length==0?Visibility.Visible:Visibility.Hidden;};
        return tb;
    }
    Window panel;
    Grid chat,memory,boxRoot;
    TextBox input,entry;
    Button send,back,book;
    TextBlock state,title,notice,memCount;
    StackPanel feed,notes,quick;
    ScrollViewer scroll;
    Image avatar;
    CheckBox auto;
    bool busy,mem,closing;
    CancellationTokenSource cancel;
    Engine model=new Engine();
    DateTime used=DateTime.UtcNow;
    static Window FloatWindow(string title){
        return new Window{Title=title,WindowStyle=WindowStyle.None,AllowsTransparency=true,Background=Brushes.Transparent,ResizeMode=ResizeMode.NoResize,ShowInTaskbar=false,
            FontFamily=new FontFamily("Microsoft YaHei UI"),UseLayoutRounding=true,WindowStartupLocation=WindowStartupLocation.Manual};
    }
    void Build(){
        panel=FloatWindow("月白 · 聊天");
        panel.Width=410;panel.Height=Math.Min(554,SystemParameters.WorkArea.Height-8);panel.Topmost=j.OnTop;
        boxRoot=Rows(70,-1);
        var frame=Box(boxRoot,"F1ECFF/FAF9FF/F5F1FE",25,T());
        frame.BorderThickness=new Thickness(1);frame.BorderBrush=B("FFFFFF");frame.Margin=new Thickness(13);
        frame.Effect=new DropShadowEffect{ShadowDepth=3,BlurRadius=23,Color=Dragon.ColorOf("33284C"),Opacity=.25};
        panel.Content=frame;
        var header=At(boxRoot,new Grid{Margin=T(17,5,14,0),Background=Brushes.Transparent});
        header.MouseLeftButtonDown+=delegate(object o,MouseButtonEventArgs e){if(e.ButtonState==MouseButtonState.Pressed)panel.DragMove();};
        var left=At(header,Row());left.HorizontalAlignment=HorizontalAlignment.Left;
        back=At(left,Btn("","back",()=>ShowMemory(false),Ink,"FFFFFF",32,6));back.Margin=T(0,0,9);back.ToolTip="返回聊天";
        avatar=At(left,new Image{Width=43,Height=43,Source=Dragon.Portrait(130,j.Tall)});
        var name=At(left,new StackPanel{VerticalAlignment=VerticalAlignment.Center,Margin=T(10)});
        title=At(name,Label("月白",17,Ink,true));
        var status=At(name,Row());status.Margin=T(0,2);
        At(status,new Ellipse{Width=7,Height=7,Margin=T(0,1,5),Fill=B("46B69C")});
        state=At(status,Label("本地陪伴",11.5,Muted));
        var controls=At(header,Row());controls.HorizontalAlignment=HorizontalAlignment.Right;
        book=At(controls,Btn("记忆簿","book",()=>ShowMemory(true),Accent,"E6DFFF",32,11));
        var hide=At(controls,Btn("","close",HidePanel,Muted,"01FFFFFF",32,6));hide.Margin=T(6);hide.ToolTip="收起聊天  Esc";
        chat=At(boxRoot,Rows(-1,49,0),1);chat.Margin=T(15,3,15,15);
        feed=new StackPanel{Margin=T(1,0,3,2)};
        scroll=At(chat,new ScrollViewer{Content=feed,VerticalScrollBarVisibility=ScrollBarVisibility.Hidden,CanContentScroll=false,PanningMode=PanningMode.VerticalOnly});
        scroll.PreviewMouseWheel+=delegate(object o,MouseWheelEventArgs e){scroll.ScrollToVerticalOffset(scroll.VerticalOffset-e.Delta*.55);e.Handled=true;};
        quick=At(chat,Row(),1);Actions();
        var composer=new Grid{MinHeight=42};var comp=At(chat,Box(composer,"FFFFFF",19,T(12,7,7,7)),2);
        comp.BorderBrush=B("E1D9F7");comp.BorderThickness=new Thickness(1);
        var textArea=At(composer,new Grid{Margin=T(0,0,48)});
        input=Input("和月白说说话…",650,textArea);
        input.PreviewKeyDown+=delegate(object o,KeyEventArgs e){
            if(e.Key==Key.Enter && (Keyboard.Modifiers&ModifierKeys.Shift)==0){e.Handled=true;if(!busy)Submit();}
        };
        send=At(composer,Btn("","send",()=>{if(busy){if(cancel!=null)cancel.Cancel();}else Submit();},"FFFFFF","8067CF/6D52B1",38,7));
        send.HorizontalAlignment=HorizontalAlignment.Right;send.ToolTip="发送  Enter   ·   换行  Shift + Enter";send.Content=Icon("send",19,"FFFFFF");
        panel.PreviewKeyDown+=delegate(object o,KeyEventArgs e){if(e.Key==Key.Escape){if(mem)ShowMemory(false);else HidePanel();e.Handled=true;}};
        panel.Closing+=delegate(object o,System.ComponentModel.CancelEventArgs e){if(!closing){e.Cancel=true;HidePanel();}};
        BuildMemory();ShowMemory(false);Fill();
    }
    void Actions(){
        quick.Children.Clear();
        var pat=At(quick,Btn("摸摸头","heart",()=>Interact("pat"),"A74677","FCE6F1",32,10));
        var magic=At(quick,Btn("星光魔法","magic",()=>Interact("magic"),"815B26","FFF0D3",32,10));magic.Margin=T(6);
        var sleep=At(quick,Btn(pet.Sleep?"叫醒她":"打个盹",pet.Sleep?"sun":"sleep",()=>Interact("sleep"),"6554A0","E9E3FC",32,10));sleep.Margin=T(6);
        var skin=At(quick,Btn("换装","swap",SwitchSkin,"48668F","E1EEFF",32,9));skin.Margin=T(6);skin.ToolTip="切换星月魔法书和白裙原型";
    }
    void Fill(){
        feed.Children.Clear();
        if(j.History.Count==0){
            var intro=At(feed,new StackPanel{Margin=T(0,5,0,5)});
            var scene=At(intro,new Grid{Height=panel.Height<500?100:170});
            At(scene,new Ellipse{Fill=B("E8E2FF/F6F3FF"),Width=scene.Height,Height=scene.Height});
            hero=At(scene,new Dragon{Tall=j.Tall,Width=scene.Height*(j.Tall?.558:1),Height=scene.Height,Clock=1.6,Pose="idle"});
            var h=At(intro,Label(j.Name.Length==0?"初次见面，我是月白。":j.Name+"，欢迎回来！",19,Ink,true));h.Margin=T(0,12,0,7);h.TextAlignment=TextAlignment.Center;
            var l=At(intro,Label(j.Name.Length==0?"你想让我怎么称呼你？":"今天想和我聊些什么？",14,Muted));l.TextAlignment=TextAlignment.Center;
            var pin=At(intro,Label("试试说「记住，我喜欢看星星」",12,"837799"));pin.Margin=T(0,22,0,5);pin.TextAlignment=TextAlignment.Center;
        }else{
            hero=null;
            Separator("最近的对话");
            foreach(var m in j.History.Skip(Math.Max(0,j.History.Count-60)))Bubble(m.content,m.role=="user");
        }
        Bottom();
    }
    Dragon hero;
    void Separator(string text){
        var l=At(feed,Label(text,11.5,"877D9B"));l.Margin=T(0,8,0,11);l.HorizontalAlignment=HorizontalAlignment.Center;
    }
    TextBlock Bubble(string text,bool mine){
        var msg=Label(text,14.5,mine?"FFFFFF":Ink);msg.LineHeight=23;
        var item=At(feed,Box(msg,mine?"8064C7/7054B2":"FFFFFF",16,T(14,9,14,10)));
        item.CornerRadius=mine?new CornerRadius(16,5,16,16):new CornerRadius(5,16,16,16);
        item.HorizontalAlignment=mine?HorizontalAlignment.Right:HorizontalAlignment.Left;item.MaxWidth=299;item.Margin=T(0,3,0,8);
        item.BorderThickness=new Thickness(mine?0:1);item.BorderBrush=B("EEE8F8");
        var menu=new ContextMenu();var copy=new MenuItem{Header="复制这条消息"};
        copy.Click+=delegate{try{Clipboard.SetText(msg.Text);}catch{}};menu.Items.Add(copy);item.ContextMenu=menu;
        return msg;
    }
    void Bottom(){scroll.Dispatcher.BeginInvoke(DispatcherPriority.Background,new Action(()=>scroll.ScrollToBottom()));}
    void BuildMemory(){
        memory=At(boxRoot,Rows(0,0,-1,0,0),1);memory.Margin=T(18,3,18,13);
        var root=new StackPanel();
        At(memory,Box(root,"FFFFFF",15,T(13,11,13,11)));
        auto=At(root,new CheckBox{Content="自动记住称呼、生日和喜好",IsChecked=j.Auto,FontSize=13.5,Foreground=B(Ink),Cursor=Cursors.Hand});
        auto.Click+=delegate{j.Auto=auto.IsChecked==true;Persist();};
        At(root,Label("也可以说「记住，…」或手动添加。内容仅在本机保存。",12,Muted)).Margin=T(0,6);
        memCount=At(memory,Label("",13,Ink,true),1);memCount.Margin=T(3,14,0,8);
        notes=new StackPanel{Margin=T(0,0,4)};
        At(memory,new ScrollViewer{Content=notes,VerticalScrollBarVisibility=ScrollBarVisibility.Auto},2);
        var writer=new Grid{MinHeight=36};At(memory,Box(writer,"FFFFFF",16,T(11,6,7,6)),3).Margin=T(0,8,0,0);
        var line=At(writer,new Grid{Margin=T(0,0,48)});
        entry=Input("添加一条记忆…",120,line);
        entry.PreviewKeyDown+=delegate(object o,KeyEventArgs e){if(e.Key==Key.Enter){e.Handled=true;Pin();}};
        var add=At(writer,Btn("","plus",Pin,"FFFFFF",Accent,34,5));add.HorizontalAlignment=HorizontalAlignment.Right;add.ToolTip="保存到记忆簿";
        var bottom=At(memory,Row(),4);bottom.Margin=T(0,5);
        var clear=At(bottom,Btn("清空聊天记录","bin",Clear,"A14D65","00FFFFFF",31,4));
        notice=At(bottom,Label("",11.5,Muted));notice.Margin=T(12);
    }
    void Pin(){
        string t=entry.Text.Trim();
        if(t=="")return;
        if(j.Put("笔记",t)){Persist();entry.Clear();Refresh();notice.Text="已添加";}else notice.Text="内容重复或已满";
    }
    void Refresh(){
        notes.Children.Clear();memCount.Text="长期记忆   "+j.Notes.Count+" / 40";notice.Text="";
        if(j.Notes.Count==0){
            var empty=At(notes,Label("还没有记忆。想让我记住什么？",13,Muted));empty.HorizontalAlignment=HorizontalAlignment.Center;empty.Margin=T(0,28);
        }
        foreach(var n in j.Notes.AsEnumerable().Reverse()){
            var line=new Grid();At(notes,Box(line,"FFFFFF",13,T(12,8,7,8))).Margin=T(0,0,0,6);
            var label=At(line,Label(n.Text(),13.5));label.Margin=T(0,0,36);
            var del=At(line,Btn("","close",()=>{
                if(busy){notice.Text="请等当前回复结束";return;}
                j.Forget(n);Persist();Refresh();notice.Text="已删除，原聊天记录仍保留";
            },Muted,"F3F0FC",28,7));
            del.ToolTip="忘记这条记忆";del.HorizontalAlignment=HorizontalAlignment.Right;
        }
    }
    void Clear(){
        if(busy){notice.Text="请等当前回复结束";return;}
        if(MessageBox.Show(panel,"清空所有聊天记录？长期记忆会保留。","月白",MessageBoxButton.OKCancel,MessageBoxImage.Question)!=MessageBoxResult.OK)return;
        j.ClearHistory();Persist();Fill();notice.Text="聊天记录已清空";
    }
    void ShowMemory(bool yes){
        mem=yes;
        title.Text=mem?"记忆簿":"月白";
        back.Visibility=memory.Visibility=mem?Visibility.Visible:Visibility.Collapsed;
        avatar.Visibility=chat.Visibility=book.Visibility=mem?Visibility.Collapsed:Visibility.Visible;
        if(yes)Refresh();else if(panel.IsVisible)input.Focus();
        Status();
    }

    void Status(){
        if(state==null)return;
        state.Text=mem?"仅保存在这台电脑":busy?(pet.Thinking?"正在想…":"正在回复…"):pet.Sleep?"打盹中 · 发消息唤醒":"本地对话";
    }
    string Motion(string raw){
        string s=raw.Trim().TrimEnd('。','！','!','？','?','吧','呀','～','~');
        if(Regex.IsMatch(s,@"^(?:月白[，,！! ]*)?(?:你好[，,！! ]*)?(?:请问|能告诉我)?你(?:现在)?(?:穿着?什么|长什么样|是什么样子|的样子|手边有什么|手上有什么|身边有什么|手里拿着什么|怀里抱着什么|坐在哪[里儿]?)(?:[，, ]*(?:手边有什么|身边有什么|手上有什么|手里有什么|在做什么|衣服|样子|吗|呢|的))*$")){
            Play("talk",2.4);
            return j.Tall?"我穿着一条白色长裙，指尖上有一小朵蓝云。它总爱跟我一起晃来晃去。":"我坐在两本厚厚的魔法书上，怀里抱着一本紫色的星月魔法书。看，旁边还有根会飞的羽毛笔！";
        }
        if(Regex.IsMatch(s,"^(摸摸头|摸摸|摸头|抱抱|抱一下|贴贴)$")){Interact("pat");return "唔，龙角旁边有点痒……再摸一下吧。";}
        if(Regex.IsMatch(s,"^(晚安|睡觉|睡吧|打个盹|休息一下|去睡觉)$")){Interact("sleep");return "晚安。下次你来找我，轻轻点一下就好。";}
        if(Regex.IsMatch(s,"^(挥挥手|挥手|打个招呼|招招手)$")){Interact("wave");return "在这儿呢！看见我了吗？";}
        if(Regex.IsMatch(s,"^(放个魔法|施法|魔法|变个魔法|星光魔法|来个魔法)$")){Interact("magic");return "送你一小捧星光，接好啦！";}
        if(Regex.IsMatch(s,"^(换装|变身|换个样子)$")){SwitchSkin();return j.Tall?"这次穿了白裙。你看，云朵也跟来了。":"还是坐在魔法书上最舒服啦。";}
        return null;
    }
    internal async Task Reply(string q){
        if(busy||q.Length==0)return;
        if(pet.Sleep){pet.Sleep=false;Actions();}
        if(hero!=null){hero=null;feed.Children.Clear();Separator(DateTime.Now.ToString("HH:mm"));}
        Bubble(q,true);
        bool learned=false;
        string reply=Motion(q);
        bool action=reply!=null;
        if(!action)reply=j.Learn(q,out learned);
        var prompt=j.Prompt(q);
        j.Add("user",q);Persist();
        if(learned)Separator("已存入记忆簿");
        var output=Bubble(reply??(model.Loaded?"正在想…":"正在唤醒本地模型…"),false);Bottom();
        if(reply==null){
            busy=true;pet.Thinking=true;Status();
            send.Content=Icon("stop",16,"FFFFFF");send.ToolTip="停止生成";
            var c=cancel=new CancellationTokenSource();
            try{
                reply=await Task.Run(()=>model.Answer(prompt,partial=>{
                    panel.Dispatcher.BeginInvoke(new Action(()=>{
                        if(cancel!=c||closing||c.IsCancellationRequested)return;
                        bool atEnd=scroll.ScrollableHeight-scroll.VerticalOffset<45;
                        if(pet.Thinking){pet.Thinking=false;Status();Play("talk",100);}
                        output.Text=partial;
                        if(atEnd)Bottom();
                    }));
                },c.Token));
            }catch(Exception ex){
                reply=c.IsCancellationRequested?"（已停止回复）":ex is FileNotFoundException?"本地模型文件不完整，请检查 engine 文件夹。":"本地模型这次没有连接成功，可以再发一次。";
                if(!c.IsCancellationRequested)model.Stop();
            }finally{
                cancel=null;c.Dispose();busy=false;pet.Thinking=false;
                send.Content=Icon("send",19,"FFFFFF");send.ToolTip="发送  Enter   ·   换行  Shift + Enter";used=DateTime.UtcNow;
            }
        }
        if(closing)return;
        output.Text=reply;
        if(!action)Play("talk",Math.Min(2.5,.55+reply.Length*.044));
        j.Add("assistant",reply);Persist();Status();
        if(mem)Refresh();
        if(!panel.IsVisible)Hint("回信写好啦，点我看看。",4);
        Bottom();
    }
    async void Submit(){
        string q=input.Text.Trim();
        if(q.Length==0 || busy)return;input.Clear();input.Focus();
        await Reply(q);
    }
}
}

