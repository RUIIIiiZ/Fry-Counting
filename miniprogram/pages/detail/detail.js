Page({
  data: {
    detailInfo: {
      fry_count: 0,
      result_image: '',
      original_image: '',
      boxes: [],
      formattedTime: ''
    }
  },

  onLoad() {
    this.loadDetailInfo()
  },

  // 加载详情信息
  loadDetailInfo() {
    wx.getStorage({
      key: 'currentDetail',
      success: res => {
        const item = res.data
        
        // 格式化时间
        const date = new Date(item.detect_time)
        const formattedTime = `${date.getFullYear()}-${(date.getMonth() + 1).toString().padStart(2, '0')}-${date.getDate().toString().padStart(2, '0')} ${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}:${date.getSeconds().toString().padStart(2, '0')}`
        
        // 预处理框信息，格式化置信度
        const processedBoxes = (item.boxes || []).map(box => ({
          ...box,
          formattedConfidence: box.confidence ? (box.confidence * 100).toFixed(2) + '%' : 'N/A'
        }))
        
        this.setData({
          detailInfo: {
            ...item,
            formattedTime: formattedTime,
            boxes: processedBoxes
          }
        })
      },
      fail: () => {
        wx.showToast({
          title: '加载详情失败',
          icon: 'error',
          complete: () => {
            wx.navigateBack()
          }
        })
      }
    })
  }
})