<template>
  <div>
    <div class="toolbar">
      <el-select v-model="selectedBoarding" placeholder="选择寄养记录" filterable style="width: 300px;" @change="load">
        <el-option v-for="b in boardings" :key="b.id" :label="b.pet?.name + ' - ' + fmtDate(b.check_in)" :value="b.id" />
      </el-select>
      <el-button type="primary" style="margin-left: 12px;" @click="openDialog()" :disabled="!selectedBoarding">新增护理</el-button>
    </div>
    <el-table :data="list" size="small" border v-loading="!selectedBoarding" :row-class-name="rowClassName">
      <el-table-column prop="care_date" label="日期" width="120">
        <template #default="{ row }">{{ fmtDate(row.care_date) }}</template>
      </el-table-column>
      <el-table-column prop="food_status" label="进食" width="100" />
      <el-table-column prop="poop_status" label="排便" width="100" />
      <el-table-column prop="mood" label="情绪" width="100" />
      <el-table-column label="照片" width="90" align="center">
        <template #default="{ row }">
          <el-image
            v-if="row.photo_url"
            :src="row.photo_url"
            :preview-src-list="[row.photo_url]"
            fit="cover"
            style="width: 50px; height: 50px; border-radius: 4px;"
            preview-teleported
          />
          <span v-else style="color: #c0c4cc;">无</span>
        </template>
      </el-table-column>
      <el-table-column label="异常标记" min-width="150">
        <template #default="{ row }">
          <template v-if="row.abnormal_tags && row.abnormal_tags.length">
            <el-tag v-for="tag in row.abnormal_tags" :key="tag" type="danger" size="small" style="margin-right: 4px;">{{ tag }}</el-tag>
          </template>
          <span v-else style="color: #c0c4cc;">-</span>
        </template>
      </el-table-column>
      <el-table-column prop="note" label="备注" />
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑护理' : '新增护理'" width="520px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="日期">
          <el-date-picker v-model="form.care_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="进食"><el-input v-model="form.food_status" /></el-form-item>
        <el-form-item label="排便"><el-input v-model="form.poop_status" /></el-form-item>
        <el-form-item label="情绪"><el-input v-model="form.mood" /></el-form-item>
        <el-form-item label="照片">
          <div class="photo-upload-area">
            <div v-if="form.photo_url" class="photo-preview-wrapper">
              <el-image :src="form.photo_url" fit="cover" style="width: 100px; height: 100px; border-radius: 4px;" preview-teleported :preview-src-list="[form.photo_url]" />
              <el-button class="photo-remove-btn" type="danger" :icon="Delete" circle size="small" @click="form.photo_url = ''" />
            </div>
            <div v-else class="photo-drop-zone" @paste.prevent="onPaste" @click="triggerFileInput" tabindex="0">
              <el-icon size="28"><Plus /></el-icon>
              <span>点击上传 / Ctrl+V 粘贴</span>
            </div>
            <input ref="fileInputRef" type="file" accept="image/*" style="display: none;" @change="onFileSelect" />
          </div>
        </el-form-item>
        <el-form-item label="异常标记">
          <el-checkbox-group v-model="form.abnormal_tags">
            <el-checkbox label="呕吐" value="呕吐" />
            <el-checkbox label="腹泻" value="腹泻" />
            <el-checkbox label="精神萎靡" value="精神萎靡" />
            <el-checkbox label="拒食" value="拒食" />
            <el-checkbox label="皮肤异常" value="皮肤异常" />
            <el-checkbox label="咳嗽" value="咳嗽" />
          </el-checkbox-group>
        </el-form-item>
        <el-form-item label="备注"><el-input v-model="form.note" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit" :loading="uploading">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Delete } from '@element-plus/icons-vue'
import { listDailyCares, createDailyCare, updateDailyCare, deleteDailyCare } from '../api/dailyCare.js'
import { listBoardings } from '../api/boarding.js'
import { uploadImage } from '../api/upload.js'

const list = ref([])
const boardings = ref([])
const selectedBoarding = ref('')
const dialogVisible = ref(false)
const uploading = ref(false)
const fileInputRef = ref(null)
const form = ref({ abnormal_tags: [] })

const ABNORMAL_OPTIONS = ['呕吐', '腹泻', '精神萎靡', '拒食', '皮肤异常', '咳嗽']

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}

function rowClassName({ row }) {
  if (row.abnormal_tags && row.abnormal_tags.length > 0) {
    return 'abnormal-row'
  }
  return ''
}

async function load() {
  if (!selectedBoarding.value) return
  list.value = await listDailyCares({ boarding_id: selectedBoarding.value })
}

async function loadBoardings() {
  boardings.value = await listBoardings({ status: 'checked_in' })
}

function openDialog(row = null) {
  form.value = row
    ? { ...row, abnormal_tags: row.abnormal_tags ? [...row.abnormal_tags] : [] }
    : { boarding_id: selectedBoarding.value, care_date: new Date().toISOString().slice(0, 10), abnormal_tags: [] }
  dialogVisible.value = true
}

function triggerFileInput() {
  fileInputRef.value?.click()
}

async function handleUpload(file) {
  if (!file) return
  uploading.value = true
  try {
    const res = await uploadImage(file)
    form.value.photo_url = res.url
    ElMessage.success('图片上传成功')
  } catch {
    ElMessage.error('图片上传失败')
  } finally {
    uploading.value = false
  }
}

function onFileSelect(e) {
  const file = e.target.files?.[0]
  handleUpload(file)
  e.target.value = ''
}

function onPaste(e) {
  const items = e.clipboardData?.items
  if (!items) return
  for (const item of items) {
    if (item.type.startsWith('image/')) {
      const file = item.getAsFile()
      handleUpload(file)
      return
    }
  }
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateDailyCare(data.id, data)
  } else {
    await createDailyCare(data)
  }
  dialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该护理记录？', '提示', { type: 'warning' })
  await deleteDailyCare(id)
  await load()
}

onMounted(() => {
  loadBoardings()
})
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }

:deep(.abnormal-row) {
  background-color: #fef0f0 !important;
}

:deep(.abnormal-row:hover > td) {
  background-color: #fde2e2 !important;
}

.photo-upload-area {
  width: 100%;
}

.photo-preview-wrapper {
  position: relative;
  display: inline-block;
}

.photo-remove-btn {
  position: absolute;
  top: -6px;
  right: -6px;
}

.photo-drop-zone {
  width: 100px;
  height: 100px;
  border: 1px dashed #d9d9d9;
  border-radius: 4px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #909399;
  font-size: 12px;
  gap: 4px;
  transition: border-color 0.2s;
}

.photo-drop-zone:hover {
  border-color: #409eff;
  color: #409eff;
}

.photo-drop-zone:focus {
  border-color: #409eff;
  color: #409eff;
  outline: none;
}
</style>
