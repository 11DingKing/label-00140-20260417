<template>
  <div class="user-management">
    <el-card class="slide-up">
      <template #header>
        <div class="card-header-row">
          <span class="card-title">用户管理</span>
          <div class="header-actions">
            <el-input v-model="keyword" placeholder="搜索用户..." :prefix-icon="Search" clearable size="small" style="width:200px;" @clear="fetchUsers" @keyup.enter="fetchUsers" />
            <el-button type="primary" size="small" @click="showCreateDialog">新建用户</el-button>
          </div>
        </div>
      </template>
      <el-table :data="users" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="nickname" label="昵称" width="120" />
        <el-table-column prop="email" label="邮箱" width="180" />
        <el-table-column label="角色" width="100">
          <template #default="{ row }">
            <el-tag :type="row.role === 'admin' ? 'danger' : ''" size="small">{{ row.role === 'admin' ? '管理员' : '普通用户' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-switch v-model="row.status" :active-value="1" :inactive-value="0" @change="toggleStatus(row)" />
          </template>
        </el-table-column>
        <el-table-column label="最后登录" width="170">
          <template #default="{ row }">{{ row.lastLogin ? new Date(row.lastLogin).toLocaleString('zh-CN') : '-' }}</template>
        </el-table-column>
        <el-table-column label="操作" width="240" min-width="240" fixed="right">
          <template #default="{ row }">
            <div class="action-btns">
              <el-button size="small" text type="primary" @click="editUser(row)">编辑</el-button>
              <el-button size="small" text type="warning" @click="showResetPwd(row)">重置密码</el-button>
              <el-popconfirm v-if="row.role !== 'admin'" title="确定删除此用户？" @confirm="deleteUser(row.id)">
                <template #reference>
                  <el-button size="small" text type="danger">删除</el-button>
                </template>
              </el-popconfirm>
            </div>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-row">
        <el-pagination v-model:current-page="page" :page-size="perPage" :total="total" layout="total, prev, pager, next" @current-change="fetchUsers" />
      </div>
    </el-card>

    <el-dialog v-model="createVisible" :title="isEdit ? '编辑用户' : '新建用户'" width="480px">
      <el-form :model="formData" :rules="formRules" ref="formRef" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="formData.username" :disabled="isEdit" />
        </el-form-item>
        <el-form-item v-if="!isEdit" label="密码" prop="password">
          <el-input v-model="formData.password" type="password" show-password />
        </el-form-item>
        <el-form-item label="昵称">
          <el-input v-model="formData.nickname" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="formData.email" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="formData.role">
            <el-option label="普通用户" value="user" />
            <el-option label="管理员" value="admin" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveUser">{{ isEdit ? '保存' : '创建' }}</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="resetPwdVisible" title="重置密码" width="400px">
      <el-form>
        <el-form-item label="新密码">
          <el-input v-model="newPassword" type="password" show-password placeholder="请输入新密码" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="resetPwdVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmResetPwd">确认重置</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { userApi } from '@/api/user'
import { Search } from '@element-plus/icons-vue'
import type { FormInstance, FormRules } from 'element-plus'

const loading = ref(false)
const users = ref<any[]>([])
const page = ref(1)
const perPage = ref(20)
const total = ref(0)
const keyword = ref('')
const createVisible = ref(false)
const isEdit = ref(false)
const saving = ref(false)
const formRef = ref<FormInstance>()
const formData = reactive({ username: '', password: '', nickname: '', email: '', role: 'user' })
const editingId = ref(0)
const resetPwdVisible = ref(false)
const resetUserId = ref(0)
const newPassword = ref('')

const formRules: FormRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

async function fetchUsers() {
  loading.value = true
  try {
    const res: any = await userApi.listUsers({ page: page.value, perPage: perPage.value, keyword: keyword.value || undefined })
    if (res.code === 200) { users.value = res.data.list; total.value = res.data.total }
  } finally { loading.value = false }
}

function showCreateDialog() {
  isEdit.value = false
  Object.assign(formData, { username: '', password: '', nickname: '', email: '', role: 'user' })
  createVisible.value = true
}

function editUser(row: any) {
  isEdit.value = true
  editingId.value = row.id
  Object.assign(formData, { username: row.username, nickname: row.nickname, email: row.email, role: row.role })
  createVisible.value = true
}

async function saveUser() {
  saving.value = true
  try {
    if (isEdit.value) {
      const res: any = await userApi.updateUser(editingId.value, { nickname: formData.nickname, email: formData.email, role: formData.role })
      if (res.code === 200) { ElMessage.success('更新成功'); createVisible.value = false; fetchUsers() }
      else ElMessage.error(res.message)
    } else {
      if (!formRef.value) return
      await formRef.value.validate()
      const res: any = await userApi.createUser(formData)
      if (res.code === 200) { ElMessage.success('创建成功'); createVisible.value = false; fetchUsers() }
      else ElMessage.error(res.message)
    }
  } finally { saving.value = false }
}

async function toggleStatus(row: any) {
  const res: any = await userApi.updateUser(row.id, { status: row.status })
  if (res.code === 200) ElMessage.success(row.status ? '已启用' : '已禁用')
  else { ElMessage.error(res.message); row.status = row.status ? 0 : 1 }
}

async function deleteUser(id: number) {
  const res: any = await userApi.deleteUser(id)
  if (res.code === 200) { ElMessage.success('删除成功'); fetchUsers() }
  else ElMessage.error(res.message)
}

function showResetPwd(row: any) {
  resetUserId.value = row.id; newPassword.value = ''; resetPwdVisible.value = true
}

async function confirmResetPwd() {
  if (!newPassword.value || newPassword.value.length < 6) { ElMessage.warning('密码长度至少6位'); return }
  const res: any = await userApi.resetPassword(resetUserId.value, newPassword.value)
  if (res.code === 200) { ElMessage.success('密码重置成功'); resetPwdVisible.value = false }
  else ElMessage.error(res.message)
}

onMounted(fetchUsers)
</script>

<style scoped lang="scss">
.card-title { font-family: var(--font-heading); font-size: var(--text-lg); font-weight: 600; }
.card-header-row { display: flex; justify-content: space-between; align-items: center; }
.header-actions { display: flex; gap: var(--spacing-2); }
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
