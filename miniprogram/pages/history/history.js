Page({
  data: {
    historyList: []
  },

  onShow() {
    this.loadHistory()
  },

  // 加载历史记录
  loadHistory() {
    wx.getStorage({
      key: 'detectionHistory',
      success: res => {
        let historyList = res.data || []
        
        // 格式化时间显示
        historyList = historyList.map(item => {
          const date = new Date(item.detect_time)
          return {
            ...item,
            formattedTime: `${date.getFullYear()}-${(date.getMonth() + 1).toString().padStart(2, '0')}-${date.getDate().toString().padStart(2, '0')} ${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`
          }
        })
        
        this.setData({
          historyList: historyList
        })
      },
      fail: () => {
        this.setData({
          historyList: []
        })
      }
    })
  },

  // 查看详情
  viewDetail(e) {
    const item = e.currentTarget.dataset.item
    const index = e.currentTarget.dataset.index
    
    // 保存当前查看的项目到全局变量或本地存储
    wx.setStorage({
      key: 'currentDetail',
      data: item
    })
    
    // 跳转到详情页面
    wx.navigateTo({
      url: '/pages/detail/detail'
    })
  }
})