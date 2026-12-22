@Entry
@Component
struct Index {
  @State tab: number = 0
  @State selected: string = '智能选择'
  @State query: string = ''
  @State phase: number = 0
  @State seconds: number = 0
  @State notice: string = ''
  private pending: number = -1
  private ticker: number = -1
  private regions: string[] = ['智能选择', '新加坡 · Singapore', '日本 · Tokyo', '美国 · Los Angeles', '德国 · Frankfurt', '英国 · London']

  aboutToDisappear(): void { this.stop() }
  private stop(): void {
    clearTimeout(this.pending)
    clearInterval(this.ticker)
    this.phase = 0
    this.seconds = 0
  }
  private connect(): void {
    if (this.phase !== 0) { this.stop(); return }
    this.phase = 1
    this.pending = setTimeout(() => {
      this.phase = 2
      this.ticker = setInterval(() => { this.seconds++ }, 1000)
    }, 1400)
  }
  private duration(): string {
    return Math.floor(this.seconds / 3600).toString().padStart(2, '0') + ':' +
      Math.floor(this.seconds % 3600 / 60).toString().padStart(2, '0') + ':' +
      (this.seconds % 60).toString().padStart(2, '0')
  }
  @Builder
  home() {
    Column({ space: 22 }) {
      Row() {
        Column({ space: 5 }) {
          Text('你的网络，由你掌控').fontSize(25).fontWeight(FontWeight.Bold).fontColor('#F4F7FF')
          Text('简单连接 · 自由探索').fontSize(14).fontColor('#91A2BF')
        }.alignItems(HorizontalAlign.Start)
        Blank()
      }.width('100%')
      Text('演示模式 · 不代理设备流量').fontSize(12).fontColor('#F4C975')
        .padding(10).backgroundColor('#302B24').borderRadius(12)
      Stack() {
        Column().width(238).height(238).backgroundColor('#111F36').borderRadius(119).border({ width: 1, color: '#243956' })
        Column().width(204).height(204).backgroundColor('#152B47').borderRadius(102).border({ width: 1, color: '#315475' })
        Button(this.phase === 1 ? '•••' : '⏻', { type: ButtonType.Circle })
          .width(160).height(160).fontSize(66).fontColor('#FFFFFF')
          .backgroundColor(this.phase === 2 ? '#13B89A' : '#2777EE')
          .onClick(() => this.connect())
      }.margin({ top: 6 })
      Column({ space: 8 }) {
        Text(this.phase === 2 ? '演示已连接' : this.phase === 1 ? '正在演示连接…' : '准备好连接了吗？')
          .fontSize(23).fontWeight(FontWeight.Bold).fontColor('#FFFFFF')
        Text(this.phase === 2 ? this.duration() : this.phase === 1 ? '点击按钮取消' : '轻触电源按钮，体验连接流程')
          .fontSize(14).fontColor('#91A2BF')
      }
      Row() {
        Text('◎').fontSize(30).fontColor('#61A8FF').margin({ right: 14 })
        Column({ space: 6 }) {
          Text('当前节点 · 示例').fontSize(12).fontColor('#91A2BF')
          Text(this.selected).fontSize(17).fontColor('#FFFFFF')
        }.alignItems(HorizontalAlign.Start)
        Blank()
        Text('›').fontSize(28).fontColor('#91A2BF')
      }.padding(18).width('100%').backgroundColor('#18263D').borderRadius(18).onClick(() => { this.tab = 1 })
      Row() {
        Column({ space: 7 }) {
          Text('↓ 下载').fontSize(12).fontColor('#91A2BF')
          Text('— KB/s').fontSize(20).fontColor('#FFFFFF')
        }.width('50%')
        Column({ space: 7 }) {
          Text('↑ 上传').fontSize(12).fontColor('#91A2BF')
          Text('— KB/s').fontSize(20).fontColor('#FFFFFF')
        }.width('50%')
      }.padding(18).backgroundColor('#132036').borderRadius(18).width('100%')
      Text('尚未接入 VPN 服务，当前网络状态不会改变。').fontSize(12).fontColor('#8092AF')
    }.width('100%')
  }
  @Builder
  servers() {
    Column({ space: 18 }) {
      Text('选择服务器').fontSize(28).fontWeight(FontWeight.Bold).fontColor('#FFFFFF').width('100%')
      Text('以下为示例节点，尚未配置服务器').fontSize(13).fontColor('#91A2BF').width('100%')
      TextInput({ placeholder: '搜索国家或城市', text: this.query })
        .onChange((value: string) => { this.query = value }).fontColor('#FFFFFF').backgroundColor('#1B2B44')
      ForEach(this.regions.filter((region: string) => region.toLowerCase().includes(this.query.toLowerCase())), (region: string) => {
        Row({ space: 12 }) {
          Text('◎').fontSize(27).fontColor('#61A8FF')
          Column({ space: 6 }) {
            Text(region).fontSize(16).fontColor('#FFFFFF')
            Text('示例节点 · 延迟未测量').fontSize(12).fontColor('#91A2BF')
          }.alignItems(HorizontalAlign.Start)
          Blank()
          Text(this.selected === region ? '✓' : '○').fontSize(22).fontColor('#48D8B3')
        }.padding(18).width('100%').backgroundColor('#18263D').borderRadius(16)
          .onClick(() => { this.stop(); this.selected = region; this.tab = 0 })
      }, (region: string) => region)
      if (this.regions.filter((region: string) => region.toLowerCase().includes(this.query.toLowerCase())).length === 0) {
        Text('没有匹配的节点').fontColor('#91A2BF').padding(24)
      }
    }.width('100%')
  }
  @Builder
  settings() {
    Column({ space: 20 }) {
      Text('设置与帮助').fontSize(28).fontWeight(FontWeight.Bold).fontColor('#FFFFFF').width('100%')
      Column({ space: 12 }) {
        Text('Aero VPN').fontSize(24).fontWeight(FontWeight.Bold).fontColor('#FFFFFF')
        Text('HarmonyOS 原生交互演示 · 1.0.0').fontSize(13).fontColor('#91A2BF')
      }.padding(24).width('100%').backgroundColor('#18263D').borderRadius(18)
      Text('连接说明\n\n本版本演示节点选择、连接、取消与断开流程。未建立 VPN 隧道，不提供加密、流量转发或 IP 地址变更。')
        .fontSize(15).fontColor('#C4D0E3').lineHeight(25).padding(20).backgroundColor('#18263D').borderRadius(18)
      Text('隐私说明\n\n本演示不请求网络权限，不收集账户、浏览记录或设备流量。所有节点都是示例数据。')
        .fontSize(15).fontColor('#C4D0E3').lineHeight(25).padding(20).backgroundColor('#18263D').borderRadius(18)
      Button('重置演示').width('100%').height(48).backgroundColor('#2777EE')
        .onClick(() => { this.stop(); this.selected = '智能选择'; this.query = ''; this.notice = '已恢复默认设置' })
      Text(this.notice).fontSize(14).fontColor('#48D8B3')
    }.width('100%')
  }
  build() {
    Column() {
      Row() {
        Text('◈  AERO VPN').fontSize(19).fontWeight(FontWeight.Bold).fontColor('#FFFFFF')
        Blank()
        Text('DEMO').fontSize(11).fontColor('#61A8FF').padding(7).backgroundColor('#1B2B44').borderRadius(6)
      }.width('100%').padding({ left: 24, right: 24, top: 18, bottom: 20 })
      Scroll() {
        Column() {
          if (this.tab === 0) { this.home() }
          else if (this.tab === 1) { this.servers() }
          else { this.settings() }
        }.padding({ left: 24, right: 24, bottom: 24 }).width('100%')
      }.layoutWeight(1).scrollBar(BarState.Off).width('100%')
      Row() {
        ForEach(['连接', '服务器', '设置'], (label: string, index: number) => {
          Text(label).fontSize(15).fontWeight(FontWeight.Medium)
            .fontColor(this.tab === index ? '#70B4FF' : '#8291AB')
            .height(62).layoutWeight(1).textAlign(TextAlign.Center).onClick(() => { this.tab = index })
        })
      }.width('100%').backgroundColor('#132036')
    }.width('100%').height('100%').backgroundColor('#0C1729')
  }
}

