<template>
  <div class="task-list-view">
    <el-card class="slide-up">
      <template #header>
        <div class="card-header-row">
          <span class="card-title">检测任务管理</span>
          <div class="filter-row">
            <el-select v-model="filterStatus" placeholder="全部状态" clearable size="small" style="width:130px;" @change="fetchTasks">
              <el-option label="等待中" value="pending" />
              <el-option label="处理中" value="processing" />
              <el-option label="已完成" value="completed" />
              <el-option label="失败" value="failed" />
            </el-select>
            <el-select v-model="filterType" placeholder="全部类型" clearable size="small" style="width:130px;" @change="fetchTasks">
              <el-option label="单图" value="single" />
              <el-option label="批量" value="batch" />
              <el-option label="视频" value="video" />
            </el-select>
          </div>
        </div>
      </template>
      <el-table :data="tasks" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column label="类型" width="80">
          <template #default="{ row }">
            <el-tag :type="row.taskType === 'single' ? '' : row.taskType === 'batch' ? 'success' : 'warning'" size="small">
              {{ row.taskType === 'single' ? '单图' : row.taskType === 'batch' ? '批量' : '视频' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="110">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small" effect="light">
              {{ statusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="进度" width="160">
          <template #default="{ row }">
            <el-progress :percentage="row.progress" :stroke-width="6" :status="row.status === 'completed' ? 'success' : row.status === 'failed' ? 'exception' : undefined" />
          </template>
        </el-table-column>
        <el-table-column prop="modelVersion" label="模型" width="110" />
        <el-table-column prop="priority" label="优先级" width="80" align="center" />
        <el-table-column label="创建时间" width="170">
          <template #default="{ row }">{{ formatDate(row.createdAt) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200" min-width="200" fixed="right">
          <template #default="{ row }">
            <div class="action-btns">
              <el-button size="small" text type="primary" @click="viewTask(row.id)">详情</el-button>
              <el-button v-if="row.status === 'pending' || row.status === 'processing'" size="small" text type="danger" @click="cancelTask(row.id)">取消</el-button>
              <el-popconfirm title="确定删除此任务？" @confirm="deleteTask(row.id)">
                <template #reference>
                  <el-button v-if="row.status !== 'processing'" size="small" text type="danger">删除</el-button>
                </template>
              </el-popconfirm>
            </div>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-row">
        <el-pagination v-model:current-page="page" :page-size="perPage" :total="total" layout="total, prev, pager, next" @current-change="fetchTasks" />
      </div>
    </el-card>

    <el-dialog v-model="detailVisible" title="任务详情" width="700px">
      <div v-if="taskDetail">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="任务ID">{{ taskDetail.id }}</el-descriptions-item>
          <el-descriptions-item label="类型">{{ taskDetail.taskType }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ statusLabel(taskDetail.status) }}</el-descriptions-item>
          <el-descriptions-item label="进度">{{ taskDetail.progress }}%</el-descriptions-item>
          <el-descriptions-item label="模型">{{ taskDetail.modelVersion }}</el-descriptions-item>
          <el-descriptions-item label="优先级">{{ taskDetail.priority }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatDate(taskDetail.createdAt) }}</el-descriptions-item>
          <el-descriptions-item label="完成时间">{{ formatDate(taskDetail.completedAt) }}</el-descriptions-item>
        </el-descriptions>
        <div v-if="taskDetail.results && taskDetail.results.length > 0" style="margin-top:16px;">
          <h4>检测结果 ({{ taskDetail.results.length }})</h4>
          <el-table :data="taskDetail.results" stripe size="small" max-height="300" style="margin-top:8px;">
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="objectCount" label="目标数" width="80" />
            <el-table-column prop="inferenceTime" label="耗时(ms)" width="100" />
            <el-table-column prop="modelVersion" label="模型" />
            <el-table-column label="时间">
              <template #default="{ row }">{{ formatDate(row.createdAt) }}</template>
            </el-table-column>
          </el-table>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { taskApi } from '@/api/task'

const loading = ref(false)
const tasks = ref<any[]>([])
const page = ref(1)
const perPage = ref(20)
const total = ref(0)
const filterStatus = ref('')
const filterType = ref('')
const detailVisible = ref(false)
const taskDetail = ref<any>(null)

function statusType(s: string) {
  const m: Record<string, string> = { pending: 'info', processing: 'warning', completed: 'success', failed: 'danger' }
  return m[s] || 'info'
}

function statusLabel(s: string) {
  const m: Record<string, string> = { pending: '等待中', processing: '处理中', completed: '已完成', failed: '失败' }
  return m[s] || s
}

function formatDate(iso: string) {
  if (!iso) return '-'
  return new Date(iso).toLocaleString('zh-CN')
}

async function fetchTasks() {
  loading.value = true
  try {
    const res: any = await taskApi.listTasks({
      page: page.value, perPage: perPage.value,
      status: filterStatus.value || undefined,
      type: filterType.value || undefined,
    })
    if (res.code === 200) {
      tasks.value = res.data.list
      total.value = res.data.total
    }
  } finally { loading.value = false }
}

async function viewTask(id: number) {
  const res: any = await taskApi.getTask(id)
  if (res.code === 200) {
    taskDetail.value = res.data
    detailVisible.value = true
  }
}

async function cancelTask(id: number) {
  const res: any = await taskApi.cancelTask(id)
  if (res.code === 200) { ElMessage.success('任务已取消'); fetchTasks() }
  else ElMessage.error(res.message)
}

async function deleteTask(id: number) {
  const res: any = await taskApi.deleteTask(id)
  if (res.code === 200) { ElMessage.success('任务已删除'); fetchTasks() }
  else ElMessage.error(res.message)
}

onMounted(fetchTasks)
</script>

<style scoped lang="scss">
.card-title { font-family: var(--font-heading); font-size: var(--text-lg); font-weight: 600; }
.card-header-row { display: flex; justify-content: space-between; align-items: center; }
.filter-row { display: flex; gap: var(--spacing-2); }
.pagination-row { display: flex; justify-content: flex-end; margin-top: var(--spacing-4); }

.action-btns {
  display: flex;
  flex-wrap: nowrap;
  align-items: center;
  gap: 4px;
  white-space: nowrap;
}
.action-btns .el-button { flex-shrink: 0; }
</style>
