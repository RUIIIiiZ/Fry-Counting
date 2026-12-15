Page({
  data: {
    previewImage: "",
    resultImage: "",
    fryCount: 0,
    loading: false,
    result: false
  },

  chooseImage() {
    wx.chooseImage({
      count: 1,
      sourceType: ["album", "camera"],
      success: res => {
        this.setData({
          previewImage: res.tempFilePaths[0],
          resultImage: "",
          fryCount: 0,
          result: false
        })
      }
    })
  },

  uploadImage() {
    if (!this.data.previewImage) {
      wx.showToast({ title: "请先选择图片", icon: "none" })
      return
    }
    const backendUrl = getApp().globalData.backendUrl.replace(/\/$/, "")
    this.setData({ loading: true, result: false })

    wx.uploadFile({
      url: backendUrl + "/detect",
      filePath: this.data.previewImage,
      name: "image",
      success: res => {
        const data = JSON.parse(res.data)

        if (data.code === 0) {
          const resultImage = backendUrl + data.data.result_image
          
          this.setData({
            fryCount: data.data.fry_count,
            resultImage: resultImage,
            result: true
          })

          // 保存检测结果到本地存储
          this.saveDetectionHistory({
            image_id: data.data.image_id,
            fry_count: data.data.fry_count,
            result_image: resultImage,
            boxes: data.data.boxes || [],
            detect_time: new Date().toISOString(),
            original_image: this.data.previewImage
          })
        } else {
          wx.showToast({ title: "检测失败", icon: "error" })
        }
      },
      fail: () => {
        wx.showToast({ title: "上传失败", icon: "error" })
      },
      complete: () => {
        this.setData({ loading: false })
      }
    })
  },

  // 保存检测历史到本地存储
  saveDetectionHistory(result) {
    wx.getStorage({ 
      key: 'detectionHistory', 
      success: res => {
        let history = res.data || []
        history.unshift(result) // 添加到数组开头
        wx.setStorage({ key: 'detectionHistory', data: history })
      },
      fail: () => {
        // 没有历史记录时创建新数组
        wx.setStorage({ key: 'detectionHistory', data: [result] })
      }
    })
  }
})