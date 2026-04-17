<template>
  <div class="model-management">
    <el-card class="slide-up">
      <template #header>
        <div class="card-header-row">
          <span class="card-title">模型管理</span>
          <div class="header-actions">
            <el-tag v-if="gpuInfo.gpuAvailable" type="success" effect="plain" round>
              GPU: {{ gpuInfo.gpuName }}
            </el-tag>
            <el-tag v-else type="warning" effect="plain" round>仅 CPU 模式</el-tag>
          </div>
        </div>
      </template>
      <div class="model-grid">
        <div v-for="model in models" :key="model.id" class="model-card" :class="{ active: model.isActive }">
          <div class="model-header">
            <span class="model-name">{{ model.name }}</span>
            <el-tag v-if="model.isActive" type="success" size="small" effect="dark">当前使用</el-tag>
            <el-tag v-else-if="model.status === 'ready'" size="small" effect="plain">就绪</el-tag>
            <el-tag v-else-if="model.status === 'downloading'" type="warning" size="small">下载中</el-tag>
            <el-tag v-else-if="model.status === 'pending'" size="small" type="info" effect="plain">未下载</el-tag>
            <el-tag v-else type="danger" size="small">错误</el-tag>
          </div>
          <p class="model-desc">{{ model.description }}</p>
          <div class="model-stats">
            <div class="stat"><span class="stat-label">mAP</span><span class="stat-val">{{ model.accuracy }}%</span></div>
            <div class="stat"><span class="stat-label">检测次数</span><span class="stat-val">{{ model.detectionCount }}</span></div>
            <div class="stat"><span class="stat-label">平均耗时</span><span class="stat-val">{{ model.avgInferenceTime ? model.avgInferenceTime.toFixed(1) + 'ms' : '-' }}</span></div>
          </div>
          <div class="model-actions">
            <el-button v-if="!model.isActive && model.status === 'ready'" type="primary" size="small" @click="activateModel(model.id)">
              设为当前
            </el-button>
            <el-popconfirm v-if="!model.isActive" title="确定删除此模型？" @confirm="deleteModel(model.id)">
              <template #reference>
                <el-button type="danger" size="small" plain>删除</el-button>
              </template>
            </el-popconfirm>
          </div>
        </div>
      </div>
    </el-card>

    <el-card class="slide-up stagger-2" style="margin-top: 24px;">
      <template #header><span class="card-title">可下载模型</span></template>
      <div class="available-models">
        <div v-for="name in gpuInfo.availableModels" :key="name" class="avail-item">
          <span class="avail-name">{{ name }}</span>
          <el-tag v-if="isModelDownloaded(name)" type="success" size="small" effect="plain">已下载</el-tag>
          <el-button
            v-else
            size="small"
            type="success"
            :loading="downloading === name"
            @click="downloadModel(name)"
          >
            下载
          </el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { modelApi } from '@/api/model'

const models = ref<any[]>([])
const gpuInfo = ref<any>({ gpuAvailable: false, availableModels: [] })
const downloading = ref('')

async function fetchModels() {
  const res: any = await modelApi.listModels()
  if (res.code === 200) models.value = res.data
}

async function fetchPerformance() {
  const res: any = await modelApi.getPerformance()
  if (res.code === 200) gpuInfo.value = res.data
}

async function activateModel(id: number) {
  const res: any = await modelApi.activateModel(id)
  if (res.code === 200) { ElMessage.success('模型已激活'); fetchModels() }
  else ElMessage.error(res.message)
}

async function deleteModel(id: number) {
  const res: any = await modelApi.deleteModel(id)
  if (res.code === 200) { ElMessage.success('模型已删除'); fetchModels() }
  else ElMessage.error(res.message)
}

function isModelDownloaded(name: string) {
  return models.value.some((m: any) => m.name === name && m.status === 'ready')
}

async function downloadModel(name: string) {
  if (isModelDownloaded(name)) {
    ElMessage.warning('该模型已下载，无需重复下载')
    return
  }
  downloading.value = name
  try {
    const res: any = await modelApi.downloadModel(name)
    if (res.code === 200) {
      ElMessage.success('模型下载完成')
      await fetchModels()
      await fetchPerformance()
    } else {
      ElMessage.error(res.message)
    }
  } catch { ElMessage.error('下载失败') }
  finally { downloading.value = '' }
}

onMounted(() => { fetchModels(); fetchPerformance() })
</script>

<style scoped lang="scss">
.card-title { font-family: var(--font-heading); font-size: var(--text-lg); font-weight: 600; }
.card-header-row { display: flex; justify-content: space-between; align-items: center; }

.model-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: var(--spacing-4); }

.model-card {
  border: 1px solid var(--neutral-200); border-radius: var(--radius-lg); padding: var(--spacing-5);
  transition: all var(--duration-normal) var(--ease-out);
  &:hover { box-shadow: var(--shadow-md); }
  &.active { border-color: var(--color-success); background: rgba(16,185,129,0.03); }

  .model-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: var(--spacing-2); }
  .model-name { font-family: var(--font-heading); font-weight: 600; font-size: var(--text-base); }
  .model-desc { font-size: var(--text-sm); color: var(--neutral-500); margin-bottom: var(--spacing-3); }
  .model-stats {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: var(--spacing-2); margin-bottom: var(--spacing-3);
    .stat { text-align: center; }
    .stat-label { font-size: var(--text-xs); color: var(--neutral-400); display: block; }
    .stat-val { font-family: var(--font-heading); font-weight: 600; font-size: var(--text-sm); }
  }
  .model-actions { display: flex; gap: var(--spacing-2); }
}

.available-models {
  display: flex; flex-direction: column; gap: var(--spacing-2);
  .avail-item {
    display: flex; justify-content: space-between; align-items: center;
    padding: var(--spacing-3); border: 1px solid var(--neutral-100); border-radius: var(--radius-md);
    .avail-name { font-weight: 500; font-family: var(--font-mono); }
  }
}
</style>
