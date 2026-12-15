Page({
  data: {
    totalCount: 0,
    totalFry: 0,
    avgFry: 0,
    dailyStats: []
  },

  onShow() {
    this.calculateStats()
  },

  // 计算统计数据
  calculateStats() {
    wx.getStorage({
      key: 'detectionHistory',
      success: res => {
        const historyList = res.data || []
        
        // 计算总检测次数
        const totalCount = historyList.length
        
        // 计算总鱼苗数量
        const totalFry = historyList.reduce((sum, item) => sum + item.fry_count, 0)
        
        // 计算平均数量
        const avgFry = totalCount > 0 ? totalFry / totalCount : 0
        
        // 按日期分组统计
        const dailyMap = new Map()
        
        historyList.forEach(item => {
          const date = new Date(item.detect_time)
          const dateStr = `${date.getFullYear()}-${(date.getMonth() + 1).toString().padStart(2, '0')}-${date.getDate().toString().padStart(2, '0')}`
          
          if (dailyMap.has(dateStr)) {
            const stats = dailyMap.get(dateStr)
            stats.count++
            stats.totalFry += item.fry_count
          } else {
            dailyMap.set(dateStr, {
              date: dateStr,
              count: 1,
              totalFry: item.fry_count
            })
          }
        })
        
        // 转换为数组并计算平均值
        const dailyStats = Array.from(dailyMap.values())
          .map(item => ({
            ...item,
            avgFry: (item.totalFry / item.count).toFixed(1)
          }))
          .sort((a, b) => new Date(b.date) - new Date(a.date)) // 按日期降序排序
        
        this.setData({
          totalCount: totalCount,
          totalFry: totalFry,
          avgFry: avgFry.toFixed(1),
          dailyStats: dailyStats
        })
        
        // 绘制图表
        this.drawChart(dailyStats)
      },
      fail: () => {
        this.setData({
          totalCount: 0,
          totalFry: 0,
          avgFry: 0,
          dailyStats: []
        })
      }
    })
  },

  // 绘制图表
  drawChart(dailyStats) {
    const ctx = wx.createCanvasContext('statsCanvas')
    
    // 画布尺寸
    const canvasWidth = 750 // rpx
    const canvasHeight = 400 // rpx
    
    // 图表边距
    const margin = 60
    const chartWidth = canvasWidth - margin * 2
    const chartHeight = canvasHeight - margin * 2
    
    if (dailyStats.length === 0) {
      // 没有数据时显示提示
      ctx.setFontSize(28)
      ctx.setFillStyle('#999999')
      ctx.setTextAlign('center')
      ctx.fillText('暂无统计数据', canvasWidth / 2, canvasHeight / 2)
      ctx.draw()
      return
    }
    
    // 准备数据
    const sortedStats = [...dailyStats].sort((a, b) => new Date(a.date) - new Date(b.date)) // 按日期升序排序
    const maxValue = Math.max(...sortedStats.map(item => item.totalFry))
    const barWidth = chartWidth / sortedStats.length * 0.6
    
    // 绘制坐标轴
    ctx.setStrokeStyle('#dddddd')
    ctx.setLineWidth(2)
    
    // X轴
    ctx.beginPath()
    ctx.moveTo(margin, canvasHeight - margin)
    ctx.lineTo(canvasWidth - margin, canvasHeight - margin)
    ctx.stroke()
    
    // Y轴
    ctx.beginPath()
    ctx.moveTo(margin, margin)
    ctx.lineTo(margin, canvasHeight - margin)
    ctx.stroke()
    
    // 绘制柱状图
    sortedStats.forEach((item, index) => {
      const barHeight = (item.totalFry / maxValue) * chartHeight
      const x = margin + index * (chartWidth / sortedStats.length) + (chartWidth / sortedStats.length - barWidth) / 2
      const y = canvasHeight - margin - barHeight
      
      // 绘制柱子
      ctx.setFillStyle('#1989fa')
      ctx.fillRect(x, y, barWidth, barHeight)
      
      // 绘制日期标签
      ctx.setFontSize(20)
      ctx.setFillStyle('#666666')
      ctx.setTextAlign('center')
      ctx.fillText(item.date.substring(5), x + barWidth / 2, canvasHeight - margin + 30)
      
      // 绘制数值标签
      ctx.setFontSize(20)
      ctx.setFillStyle('#333333')
      ctx.fillText(item.totalFry, x + barWidth / 2, y - 10)
    })
    
    ctx.draw()
  }
})