<template>
  <div class="dashboard">
    <div class="stat-cards">
      <div
        v-for="(card, idx) in statCards"
        :key="card.title"
        class="stat-card slide-up"
        :class="[`stagger-${idx + 1}`]"
        :style="{ '--card-color': card.color }"
      >
        <div class="stat-icon">
          <el-icon :size="24"><component :is="card.icon" /></el-icon>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ card.value }}</span>
          <span class="stat-title">{{ card.title }}</span>
        </div>
      </div>
    </div>

    <div class="dashboard-grid">
      <el-card class="quick-actions slide-up stagger-5">
        <template #header>
          <span class="card-title">快速开始</span>
        </template>
        <div class="action-grid">
          <div class="action-item" @click="$router.push('/detect/single')">
            <div class="action-icon" style="background: rgba(99,102,241,0.1);">
              <el-icon :size="28" color="#6366f1"><Picture /></el-icon>
            </div>
            <span class="action-label">单图检测</span>
            <span class="action-desc">上传图片，实时检测</span>
          </div>
          <div class="action-item" @click="$router.push('/detect/batch')">
            <div class="action-icon" style="background: rgba(6,182,212,0.1);">
              <el-icon :size="28" color="#06b6d4"><Files /></el-icon>
            </div>
            <span class="action-label">批量检测</span>
            <span class="action-desc">多图同时处理</span>
          </div>
          <div class="action-item" @click="$router.push('/detect/video')">
            <div class="action-icon" style="background: rgba(245,158,11,0.1);">
              <el-icon :size="28" color="#f59e0b"><VideoCamera /></el-icon>
            </div>
            <span class="action-label">视频检测</span>
            <span class="action-desc">视频文件分析</span>
          </div>
          <div class="action-item" @click="$router.push('/tasks')">
            <div class="action-icon" style="background: rgba(16,185,129,0.1);">
              <el-icon :size="28" color="#10b981"><List /></el-icon>
            </div>
            <span class="action-label">任务管理</span>
            <span class="action-desc">查看检测任务</span>
          </div>
        </div>
      </el-card>

      <el-card class="recent-results slide-up stagger-6">
        <template #header>
          <div class="card-header-row">
            <span class="card-title">最近检测</span>
            <el-button text type="primary" @click="$router.push('/tasks')">查看全部</el-button>
          </div>
        </template>
        <div v-if="recentResults.length > 0" class="result-list">
          <div v-for="item in recentResults" :key="item.id" class="result-item">
            <div class="result-thumb">
              <el-icon :size="20" color="#6366f1"><Picture /></el-icon>
            </div>
            <div class="result-info">
              <span class="result-type">
                {{ item.detectionType === 'single' ? '单图' : item.detectionType === 'batch' ? '批量' : '视频' }}检测
              </span>
              <span class="result-meta">
                检测到 {{ item.objectCount }} 个目标 · {{ item.inferenceTime }}ms
              </span>
            </div>
            <span class="result-time">{{ formatTime(item.createdAt) }}</span>
          </div>
        </div>
        <el-empty v-else description="暂无检测记录" :image-size="80" />
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useDetectionStore } from '@/stores/detection'
import { useAuthStore } from '@/stores/auth'
import { userApi } from '@/api/user'

const detectionStore = useDetectionStore()
const authStore = useAuthStore()
const dashboardData = ref<any>({})

const statCards = computed(() => [
  {
    title: '总检测次数',
    value: detectionStore.statistics?.totalDetections ?? dashboardData.value.totalDetections ?? 0,
    icon: 'Camera',
    color: '#6366f1',
  },
  {
    title: '检测目标数',
    value: detectionStore.statistics?.totalObjects ?? dashboardData.value.totalObjects ?? 0,
    icon: 'Aim',
    color: '#06b6d4',
  },
  {
    title: '平均耗时',
    value: `${detectionStore.statistics?.avgInferenceTime ?? 0}ms`,
    icon: 'Timer',
    color: '#f59e0b',
  },
  {
    title: authStore.isAdmin ? '系统用户数' : '今日检测',
    value: dashboardData.value.totalUsers ?? detectionStore.statistics?.typeStats?.single ?? 0,
    icon: authStore.isAdmin ? 'User' : 'TrendCharts',
    color: '#10b981',
  },
])

const recentResults = computed(() => detectionStore.statistics?.recentDetections ?? [])

function formatTime(iso: string) {
  if (!iso) return ''
  const d = new Date(iso)
  const now = new Date()
  const diff = now.getTime() - d.getTime()
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  return d.toLocaleDateString('zh-CN')
}

onMounted(async () => {
  if (!localStorage.getItem('access_token')) return
  try {
    await detectionStore.fetchStatistics()
  } catch (_) {}
  if (authStore.isAdmin) {
    try {
      const res: any = await userApi.getDashboard()
      if (res.code === 200) dashboardData.value = res.data
    } catch {}
  }
})
</script>

<style scoped lang="scss">
.dashboard {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-6);
}

.stat-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--spacing-4);
}

.stat-card {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  padding: var(--spacing-5);
  display: flex;
  align-items: center;
  gap: var(--spacing-4);
  border: 1px solid var(--neutral-200);
  transition: all var(--duration-normal) var(--ease-out);

  &:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-md);
    border-color: var(--card-color);
  }

  .stat-icon {
    width: 48px;
    height: 48px;
    border-radius: var(--radius-lg);
    background: color-mix(in srgb, var(--card-color) 10%, transparent);
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--card-color);
  }

  .stat-info {
    display: flex;
    flex-direction: column;
  }

  .stat-value {
    font-family: var(--font-heading);
    font-size: var(--text-2xl);
    font-weight: 700;
    color: var(--neutral-900);
  }

  .stat-title {
    font-size: var(--text-sm);
    color: var(--neutral-500);
    margin-top: 2px;
  }
}

.dashboard-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--spacing-6);
}

.card-title {
  font-family: var(--font-heading);
  font-size: var(--text-lg);
  font-weight: 600;
}

.card-header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.action-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--spacing-4);
}

.action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-2);
  padding: var(--spacing-5);
  border-radius: var(--radius-lg);
  border: 1px solid var(--neutral-200);
  cursor: pointer;
  transition: all var(--duration-normal) var(--ease-out);
  text-align: center;

  &:hover {
    border-color: var(--color-primary-light);
    background: var(--color-primary-bg);
    transform: translateY(-2px);
    box-shadow: var(--shadow-md);
  }

  .action-icon {
    width: 56px;
    height: 56px;
    border-radius: var(--radius-lg);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .action-label {
    font-weight: 600;
    color: var(--neutral-800);
    font-size: var(--text-sm);
  }

  .action-desc {
    font-size: var(--text-xs);
    color: var(--neutral-500);
  }
}

.result-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.result-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  padding: var(--spacing-3);
  border-radius: var(--radius-md);
  transition: background var(--duration-fast) ease;

  &:hover {
    background: var(--neutral-50);
  }

  .result-thumb {
    width: 40px;
    height: 40px;
    border-radius: var(--radius-md);
    background: var(--color-primary-bg);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .result-info {
    flex: 1;
    display: flex;
    flex-direction: column;
  }

  .result-type {
    font-size: var(--text-sm);
    font-weight: 500;
    color: var(--neutral-800);
  }

  .result-meta {
    font-size: var(--text-xs);
    color: var(--neutral-500);
  }

  .result-time {
    font-size: var(--text-xs);
    color: var(--neutral-400);
  }
}
</style>
