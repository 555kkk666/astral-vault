using System;
using System.Collections.Generic;
using System.Windows;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.IO;

namespace Moon {
public class Dragon : FrameworkElement {
    const string Ink="493358";
    static readonly Dictionary<string,Brush> brushes=new Dictionary<string,Brush>();
    static readonly Dictionary<string,Pen> pens=new Dictionary<string,Pen>();
    static readonly Dictionary<string,Geometry> shapes=new Dictionary<string,Geometry>();
    public static Color ColorOf(string s){return (Color)ColorConverter.ConvertFromString("#"+s);}
    public static Brush B(string s){
        if(s==null)return null; Brush b;
        if(!brushes.TryGetValue(s,out b)){
            var a=s.Split('/');
            if(a.Length==1)b=new SolidColorBrush(ColorOf(s));
            else {
                var g=new LinearGradientBrush{StartPoint=new Point(.4,0),EndPoint=new Point(.55,1)};
                for(int i=0;i<a.Length;i++)g.GradientStops.Add(new GradientStop(ColorOf(a[i]),i/(a.Length-1.0)));
                b=g;
            }
            b.Freeze();brushes[s]=b;
        }return b;
    }
    static Pen P(string s,double w){
        if(s==null||w==0)return null;
        Pen p; string k=s+w;
        if(!pens.TryGetValue(k,out p)){
            p=new Pen(B(s),w){LineJoin=PenLineJoin.Round,StartLineCap=PenLineCap.Round,EndLineCap=PenLineCap.Round};
            p.Freeze();pens[k]=p;
        }return p;
    }
    DrawingContext d;
    void Path(string f,string g,double w=4.5,string c=Ink){
        Geometry h;
        if(!shapes.TryGetValue(g,out h)){h=Geometry.Parse(g);h.Freeze();shapes[g]=h;}
        d.DrawGeometry(B(f),P(c,w),h);
    }
    void Line(string g,string c=Ink,double w=3){Path(null,g,w,c);}
    void E(double x,double y,double rx,double ry,string f,double w=0,string c=Ink){
        d.DrawEllipse(B(f),P(c,w),new Point(x,y),rx,ry);
    }
    void Move(double x,double y){d.PushTransform(new TranslateTransform(x,y));}
    void Scale(double x,double y,double cx,double cy){d.PushTransform(new ScaleTransform(x,y,cx,cy));}
    void Rot(double a,double x,double y){d.PushTransform(new RotateTransform(a,x,y));}
    void Pop(int n=1){for(int i=0;i<n;i++)d.Pop();}


    // Coordinates stay in the native artboards. The sources on disk are unmodified.
    public double Clock,XLook,YLook,Age;
    public string Pose="idle";
    public bool Sleep,Thinking,Tall;
    public Dragon(){RenderOptions.SetBitmapScalingMode(this,BitmapScalingMode.HighQuality);}
    static readonly Dictionary<string,Rect> extents=new Dictionary<string,Rect>();
    static readonly Dictionary<string,BitmapSource> layers=new Dictionary<string,BitmapSource>();
    static readonly Dictionary<string,BitmapSource> art=new Dictionary<string,BitmapSource>();
    static BitmapSource Load(string filename){
        BitmapSource src;
        if(!art.TryGetValue(filename,out src)){
            var im=new BitmapImage();
            im.BeginInit();im.CacheOption=BitmapCacheOption.OnLoad;
            im.UriSource=new Uri(System.IO.Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"art",filename));
            im.EndInit();im.Freeze();art[filename]=im;src=im;
        }return src;
    }
    // Draw each joint only once into the retained texture cache.
    void Part(string clip,string file=null){
        if(file==null)file=Tall?"gown.png":"rest.png";BitmapSource layer;
        string k=file+clip;
        if(!layers.TryGetValue(k,out layer)){
            var src=Load(file);
            var mask=Geometry.Parse(clip);var b=mask.Bounds;
            var bounds=new Rect(Math.Floor(b.Left)-1,Math.Floor(b.Top)-1,Math.Ceiling(b.Width)+3,Math.Ceiling(b.Height)+3);
            extents[k]=bounds;
            var v=new DrawingVisual();
            using(var g=v.RenderOpen()){
                g.PushTransform(new TranslateTransform(-bounds.Left,-bounds.Top));g.PushClip(mask);g.DrawImage(src,new Rect(0,0,src.PixelWidth,src.PixelHeight));g.Pop();g.Pop();
            }
            var rt=new RenderTargetBitmap((int)bounds.Width,(int)bounds.Height,96,96,PixelFormats.Pbgra32);
            rt.Render(v);rt.Freeze();layers[k]=layer=rt;
        }
        d.DrawImage(layer,extents[k]);
    }
    static readonly RadialGradientBrush glow=new RadialGradientBrush(ColorOf("FFFFFBD0"),ColorOf("00FFCE80"));
    void Star(double x,double y,double r,double a=0){
        Move(x,y);Rot(a,0,0);Scale(r/10,r/10,0,0);
        d.PushOpacity(.2);d.DrawEllipse(glow,null,new Point(),15,15);Pop();
        Path("FFFDCB/FFD67C/FFF4B8","M0,-12 Q1,-1 10,0 Q1,1 0,12 Q-1,1 -10,0 Q-1,-1 0,-12Z",.65,"E99849");
        E(0,0,2.6,3,"FFFFFF");Pop(3);
    }
    void Heart(double x,double y,double r,double a){
        Move(x,y);Rot(a,0,0);Scale(r/10,r/10,0,0);
        Path("FFCEF0/FF80B4","M0,10 C-23,-4 -9,-16 0,-7 C9,-16 23,-4 0,10Z",1.6,"FFF6FB");
        E(-5,-4,2,2,"FFF4F8");Pop(3);
    }
    // Book, flying quill, tail and two articulated wings.
    const string Book=@"M130,864 L1005,869 L1101,869 L1102,1235 L132,1235Z";
    const string Tail=@"M941,731 L1128,704 L1128,688 L1019,673 L1010,639 L966,536 L966,480 L1254,467 L1254,860 L1040,875 L955,875Z";
    const string Quill=@"M0,104 L227,112 L238,148 L146,285 L58,358 L56,379 L0,380Z";
    const string WingL=@"M303,505 L279,454 L285,429 L263,404 L238,406 L161,366 L27,369 L27,555 L165,567 L201,634 L274,568 L319,566 L350,525Z";
    const string WingR=@"M861,480 L903,406 L900,364 L935,299 L1103,243 L1126,309 L1105,467 L988,556 L948,518 L878,500Z";
    const string HairAndBody=@"M233,361 L186,334 L287,224 L281,80 L437,17 L536,0 L793,0 L904,250 L922,353 L889,360 L887,438 L879,493 L980,549 L1008,620 L1010,695 L1047,733 L1036,815 L975,873 L838,896 L720,914 L685,920 L620,1056 Q600,1117 565,1113 L586,1162 L486,1177 L448,1084 L456,1046 L506,935 Q356,989 278,940 L265,974 L304,1061 L146,1127 L17,1108 L0,666 L59,654 L89,562 L165,567 L181,589 L230,626 L291,556 L335,527 L313,481 L284,476 L294,423 L255,402 L236,388Z";
    const string Hand=@"M786,461 Q778,444 782,434 L775,407 Q776,394 786,402 L797,421 L819,382 Q832,368 834,382 L824,410 L830,414 L854,390 Q866,383 865,396 L843,424 L846,426 L873,415 Q884,415 878,427 L851,442 L853,445 L875,448 Q886,456 874,459 L850,459 Q843,471 831,475 L830,513 L808,515 L785,500 L780,489Z";
    void Chibi(){
        double t=Clock,s=Age;
        bool wave=Pose=="wave",happy=Pose=="pat",drag=Pose=="drag",magic=Pose=="magic"||Pose=="jump";
        double f=Sleep?.25:1, breath=Math.Sin(t*(Sleep?1.7:2.75)), flutter=Math.Sin(t*3.2), energy=magic?Math.Pow(Math.Sin(s*Math.PI/2.25),2):0;
        double blink=1-Math.Min(1,Math.Abs((t+.6)%4.32-3.9)*9);
        double floatUp=energy*69;
        double sway=(drag?3*Math.Sin(t*7):0)+energy*1.5*Math.Cos(t*4);
        Move(0,-floatUp);Rot(sway,628,910);
        Part(Book);
        Rot(-1.25+Math.Sin(t*2.1)*1.7*f+Math.Sin(t*5)*energy*3.6,957,827);Part(Tail); Pop();
        double wings=(Math.Sin(t*3.6)*2.8*f+energy*9*Math.Sin(13*s));
        Rot(wings,339,551);Part(WingL);Pop();
        Rot(-wings,877,490);Part(WingR);Pop();
        Rot(Thinking?-2:happy?Math.Sin(s*6)*1.6:Sleep?-2:(XLook*.75+.48*flutter),623,783);
        Scale(1,1+.007*breath-(Sleep?.012:0),620,875);
        Part(HairAndBody);
        double close=happy||Sleep?1:Math.Min(1,blink*1.9);
        if(close<1){
            d.PushOpacity(1-close);
            Part("M466,315 Q541,248 632,252 L730,251 Q790,312 739,379 Q652,372 630,376 Q591,382 570,416 L493,463 Q414,421 466,315Z","book.png");Pop();
        }
        if(wave){
            // Rebuild the small patch behind her raised palm before turning her wrist.
            double turn=(wave?13*Math.Sin(s*12):flutter*2.5*f);
            d.PushClip(Geometry.Parse(Hand));
            Path("DAC9E5/B095CE/FFFDFA","M757,355 L901,354 L904,532 L746,533 Z",0);
            Path("FFF3F0/FFE2E2","M764,373 Q839,392 824,482 L801,518 L752,491Z",0);
            Line("M780,409 Q760,448 760,476","FFFEFF",19);
            Pop();
            Rot(turn,810,492);Part(Hand);Pop();
            Part("M761,481 Q780,471 795,507 Q799,519 816,510 Q832,505 841,521 L842,545 L780,543 L755,508Z");
        }
        if(close<.1){
            d.PushOpacity(.5+.44*Math.Sin(t*3.8));
            E(524+XLook*7,366+YLook*5,7,7,"FFFFFF");E(684+XLook*7,308+YLook*5,7,7,"FFFFFF");Pop();
        }
        if(!Sleep && (happy||wave||Pose=="talk"||Pose=="magic"||Math.Sin(t*.72)>.76)){
            double open=Pose=="talk"?.66+.34*Math.Sin(s*18):1;
            Scale(1,open,630,405);
            Part("M583,402 Q619,379 660,378 L671,432 L620,456 L588,441Z","book.png");Pop();
        }
        Pop(4);
        Move(energy*90+Math.Sin(t*1.9)*12,18*Math.Sin(t*2.3)-energy*55);
        Rot(Math.Sin(t*2.1)*6+energy*22,133,265);Part(Quill);Pop(2);
        Star(902,172+flutter*7,26+6*breath); Star(958,260,13+5*flutter);
        Star(1140,442-7*breath,23-7*flutter);Star(47,621+10*breath,18+6*flutter);
        Star(143,337,9-3*flutter);Star(247,111,10+5*breath);Star(1131,893+flutter*8,21+6*flutter);
        Star(1091,930,9+3*breath);
        if(magic)Star(635,622-floatUp,64*energy,s*130);
    }


    const string TallBody=@"M196,110 L275,7 L635,0 L731,325 L734,384 L790,339 L863,390 L837,453 L727,484 L745,549 L741,569 L708,573 Q682,554 693,659 L699,731 L777,814 L775,832 L760,855 L733,865 L752,918 L728,953 L729,1040 L702,1104 L636,1190 L683,1374 L727,1400 L936,1472 L937,1679 L24,1679 L0,1351 L54,1320 L54,989 L234,756 L263,667 L287,554 L135,659 L134,361Z";
    const string TallL=@"M277,551 L237,574 L88,690 L20,845 L40,982 L122,878 L198,803 L198,785 L249,726 L275,617Z";
    const string TallR=@"M687,549 L779,561 L906,676 L937,916 L902,950 L815,848 L745,757 L686,726 L680,655Z";
    const string TallTail=@"M702,808 L885,824 L936,1003 L936,1193 L831,1342 L717,1393 L672,1330 L658,1259 L693,1210 L712,1044 L681,942Z";
    void Gown(){
        double t=Clock,s=Age;
        bool wave=Pose=="wave",happy=Pose=="pat",magic=Pose=="magic",drag=Pose=="drag";
        double f=Sleep?.25:1, breath=Math.Sin(t*(Sleep?1.7:2.2)),flutter=Math.Sin(t*3.2),energy=magic?Math.Pow(Math.Sin(s*Math.PI/2.25),2):0;
        double flap=2.3*f*flutter+energy*5.5*Math.Sin(11*s);
        Move(0,breath*5-42*energy);Rot(drag?2.6*Math.Sin(t*6):.47*breath+XLook*.95,464,840);
        Rot(-.65+Math.Sin(t*2)*1.9*f,706,862);Part(TallTail);Pop();
        Rot(flap,273,593);Part(TallL);Pop();
        Rot(-flap,696,593);Part(TallR);Pop();
        Scale(1,1+breath*.0035,467,1460);Part(TallBody);
        double blink=1-Math.Min(1,Math.Abs((t+.6)%4.32-3.9)*8);
        if(Sleep||happy||blink>0){
            d.PushOpacity(Sleep||happy?1:Math.Min(1,blink*1.9));
            Path("FFEBEF/FFF1F3","M391,254 Q410,241 435,255 L438,273 L409,278 L393,267Z M470,237 Q489,221 521,226 L505,250 L478,255Z",0);
            Line(happy?"M394,267 Q406,252 432,264 M476,244 Q494,225 513,238":"M394,261 Q404,273 430,263 M475,242 Q495,251 512,234","462A47",4);Pop();
        }else{
            E(423+XLook*3,262+YLook*2,2.7,2.7,"F2FFFFFF");E(495+XLook*3,238+YLook*2,2.7,2.7,"F2FFFFFF");
        }
        if(Pose=="talk"||wave||happy){
            Rot(-16,463,294);E(462,295,10,6,"FFF3F4");
            if(Pose=="talk")E(462,295,5,3+2*Math.Sin(s*18),"A35C6D/FFA9BB",.8,"7D4457");
            else Line("M454,292 Q462,300 470,292","B66F82",2.2);
            Pop();
        }
        Pop();
        Move((wave?Math.Sin(s*9)*36:f*flutter*12)+XLook*18,-17+Math.Sin(t*3.5)*17-energy*68);
        Rot(8*flutter+(wave?Math.Sin(s*11)*24:0),832,277);
        Part("M748,175 L925,171 L924,344 L748,341Z");Pop(2);
        Star(808,329,11+3*breath);Star(878,186,13+4*flutter);
        if(magic)Star(741,354,54*energy,s*130);
        Pop(2);
    }
    protected override void OnRender(DrawingContext ctx){
        d=ctx;
        double w=Tall?937:1254,h=Tall?1679:1254;
        Scale(ActualWidth/w,ActualHeight/h,0,0);
        Scale(.91,.91,w*.5,h*.81);
        if(Tall)Gown();else Chibi();
        if(Sleep){
            for(int i=0;i<3;i++){
                double u=(Clock*.28+i/3.0)%1;d.PushOpacity(Math.Sin(u*Math.PI));
                Move(w*(.68+.11*u),h*(.185-.13*u));Scale(1.2+u*1.4,1.2+u*1.4,0,0);
                Line("M0,0 L14,0 L0,16 L14,16","FFFFFF",7);Line("M0,0 L14,0 L0,16 L14,16","7760AA",3.5);Pop(3);
            }
        } else if(Thinking){
            for(int i=0;i<3;i++)E(w*.69+42*i,h*.124-13*Math.Sin(Clock*6-i),14,14,"FFD686",4,"FFFFFF");
        }
        if(Pose=="pat" || Pose=="magic"||Pose=="wave"){
            for(int i=0;i<9;i++){
                double u=(Age*.68+i/9.0)%1;
                d.PushOpacity(Math.Sin(u*Math.PI));
                double x=w*(.5+.42*Math.Cos(4.88*i+u)),y=h*(.69-.7*u);
                if(Pose=="pat")Heart(x,y,25+15*Math.Sin(i),i*19%50-25);
                else Star(x,y,21+12*Math.Cos(i),u*90);
                Pop();
            }
        }
        Pop(2);
    }
    public static BitmapSource Portrait(int px,bool tall=false){
        string k="avatar"+px+tall;
        if(!art.ContainsKey(k)){
            var v=new DrawingVisual();
            using(var dc=v.RenderOpen()){
                dc.PushClip(new EllipseGeometry(new Point(px*.5,px*.5),px*.5,px*.5));
                dc.DrawRectangle(B("E8E2FF/FFF6FC"),null,new Rect(0,0,px,px));
                dc.PushTransform(new ScaleTransform(px/(tall?364.0:657),px/(tall?364.0:657)));
                dc.DrawImage(Load(tall?"gown.png":"book.png"),tall?new Rect(-270,-18,937,1679):new Rect(-255,-12,1254,1254));
            }
            var img=new RenderTargetBitmap(px,px,96,96,PixelFormats.Pbgra32);img.Render(v);img.Freeze();art[k]=img;
        }
        return art[k];
    }
    public static byte[] PNG(Visual a,int w,int h,double factor){
        var img=new RenderTargetBitmap((int)(w*factor),(int)(h*factor),96*factor,96*factor,PixelFormats.Pbgra32);
        img.Render(a);
        var enc=new PngBitmapEncoder();enc.Frames.Add(BitmapFrame.Create(img));
        using(var stream=new MemoryStream()){enc.Save(stream);return stream.ToArray();}
    }
    public static void Sheet(string folder){
        Directory.CreateDirectory(folder);
        foreach(bool tall in new[]{false,true})
        foreach(string name in new[]{"idle","pat","wave","magic","think","sleep","talk"}){
            int w=tall?229:360,h=tall?410:360;
            var a=new Dragon{Tall=tall,Pose=name,Clock=2.05,Age=name=="magic"?1.1:.4,Sleep=name=="sleep",Thinking=name=="think"};
            a.Measure(new Size(w,h));a.Arrange(new Rect(0,0,w,h));
            File.WriteAllBytes(System.IO.Path.Combine(folder,(tall?"tall-":"")+name+".png"),PNG(a,w,h,name=="idle"?2:1));
        }
        var png=new PngBitmapEncoder();png.Frames.Add(BitmapFrame.Create(Portrait(192)));
        using(var stream=new MemoryStream()){
            png.Save(stream);var buffer=stream.ToArray();
            using(var wr=new BinaryWriter(File.Create(System.IO.Path.Combine(folder,"moon.ico")))){
                wr.Write(new byte[]{0,0,1,0,1,0,192,192,0,0,1,0,32,0});
                wr.Write(buffer.Length);wr.Write(22);wr.Write(buffer);
            }
        }
    }
}
}






