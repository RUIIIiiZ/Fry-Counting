App({
  globalData: {
    userInfo: null,
    backendUrl: 'http://127.0.0.1:5000'
  },
  onLaunch() {
    // 初始化时可以加载本地存储的用户数据等
    console.log('小程序启动');
  },
  onShow() {
    console.log('小程序显示');
  },
  onHide() {
    console.log('小程序隐藏');
  }
})