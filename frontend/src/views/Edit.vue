<template>
  <div class="edit-page">
    <div class="header">
      <h2 class="page-title">{{ isEdit ? '编辑简谱' : '新建简谱' }}</h2>
    </div>
    
    <el-card class="form-card" shadow="never">
        <el-form ref="formRef" :model="form" label-width="100px" :rules="rules" status-icon>
            <el-row :gutter="40">
                <el-col :span="12">
                    <el-form-item label="标题" prop="title">
                        <el-input v-model="form.title" placeholder="请输入简谱标题" size="large" />
                    </el-form-item>
                </el-col>
                <el-col :span="12">
                    <el-form-item label="所属歌单" prop="playlist_id">
                        <el-select v-model="form.playlist_id" placeholder="请选择歌单" size="large" style="width: 100%">
                            <el-option v-for="p in playlistStore.playlists" :key="p.id" :label="p.name" :value="p.id" />
                        </el-select>
                    </el-form-item>
                </el-col>
            </el-row>

            <el-row :gutter="40">
                <el-col :span="12">
                    <el-form-item label="歌手">
                        <el-input v-model="form.singer" placeholder="原唱歌手" />
                    </el-form-item>
                </el-col>
                <el-col :span="12">
                    <el-form-item label="作曲">
                        <el-input v-model="form.composer" placeholder="作曲家" />
                    </el-form-item>
                </el-col>
            </el-row>

            <el-row :gutter="40">
                <el-col :span="12">
                    <el-form-item label="作词">
                        <el-input v-model="form.lyricist" placeholder="作词人" />
                    </el-form-item>
                </el-col>
                <el-col :span="12">
                    <el-form-item label="扒谱/制谱">
                        <el-input v-model="form.transcriber" placeholder="扒谱人姓名" />
                    </el-form-item>
                </el-col>
            </el-row>

            <el-form-item label="备注">
                <el-input v-model="form.notes" type="textarea" :rows="3" placeholder="练习心得、注意事项等..." />
            </el-form-item>

            <div class="section-divider">文件上传</div>

            <el-row :gutter="40">
                <el-col :span="12">
                    <el-form-item label="封面图片">
                        <div class="upload-wrapper">
                            <el-upload 
                                action="#" 
                                :auto-upload="false" 
                                :limit="1" 
                                :on-change="(file) => handleFileChange('cover_file', file)"
                                :on-remove="() => handleFileRemove('cover_file')"
                                list-type="picture"
                                class="custom-upload"
                            >
                                <el-button type="primary" plain size="small"><el-icon><Picture /></el-icon> 选择图片</el-button>
                            </el-upload>
                            <div v-if="currentFiles.cover_path" class="existing-file">
                                当前: <a :href="getImageUrl(currentFiles.cover_path)" target="_blank" class="link">查看图片</a>
                            </div>
                        </div>
                    </el-form-item>
                </el-col>
            </el-row>
            
            <el-form-item label="简谱类型">
                <el-radio-group v-model="form.sheet_type">
                    <el-radio label="file">文件上传</el-radio>
                    <el-radio label="text">文本输入</el-radio>
                </el-radio-group>
            </el-form-item>

            <el-form-item label="简谱内容" v-if="form.sheet_type === 'text'">
                <el-input v-model="form.sheet_text" type="textarea" :rows="15" placeholder="请输入简谱文本 (支持 Markdown 格式)..." />
            </el-form-item>

            <el-row :gutter="40" v-else>
                <el-col :span="12">
                    <el-form-item label="简谱文件">
                        <div class="upload-wrapper">
                            <el-upload 
                                action="#" 
                                :auto-upload="false" 
                                :limit="1" 
                                :on-change="(file) => handleFileChange('sheet_file', file)"
                                :on-remove="() => handleFileRemove('sheet_file')"
                                class="custom-upload"
                            >
                                <el-button type="primary" plain size="small"><el-icon><Document /></el-icon> 选择图片/PDF</el-button>
                            </el-upload>
                            <div v-if="currentFiles.sheet_path" class="existing-file">
                                当前: <a :href="getImageUrl(currentFiles.sheet_path)" target="_blank" class="link">查看简谱</a>
                            </div>
                        </div>
                    </el-form-item>
                </el-col>
            </el-row>

            <el-row :gutter="40">
                <el-col :span="8">
                    <el-form-item label="原曲音频">
                        <el-radio-group v-model="audioInputType.original" size="small" style="margin-bottom: 10px">
                            <el-radio-button label="file">文件上传</el-radio-button>
                            <el-radio-button label="url">在线链接</el-radio-button>
                        </el-radio-group>
                        
                        <div v-if="audioInputType.original === 'file'" class="upload-wrapper">
                            <el-upload 
                                action="#" 
                                :auto-upload="false" 
                                :limit="1" 
                                :on-change="(file) => handleFileChange('audio_original_file', file)"
                                :on-remove="() => handleFileRemove('audio_original_file')"
                                accept="audio/*"
                                class="custom-upload"
                            >
                                <el-button size="small"><el-icon><Headset /></el-icon> 选择音频</el-button>
                            </el-upload>
                            <div v-if="currentFiles.audio_original_path && !files.audio_original_file" class="existing-file text-truncate">
                                已存在: {{ isUrl(currentFiles.audio_original_path) ? '在线链接' : '本地文件' }}
                            </div>
                        </div>
                        <div v-else>
                             <el-input v-model="form.audio_original_url" placeholder="https://..." clearable />
                        </div>
                    </el-form-item>
                </el-col>
                <el-col :span="8">
                    <el-form-item label="伴奏音频">
                        <el-radio-group v-model="audioInputType.backing" size="small" style="margin-bottom: 10px">
                            <el-radio-button label="file">文件上传</el-radio-button>
                            <el-radio-button label="url">在线链接</el-radio-button>
                        </el-radio-group>
                        
                        <div v-if="audioInputType.backing === 'file'" class="upload-wrapper">
                            <el-upload 
                                action="#" 
                                :auto-upload="false" 
                                :limit="1" 
                                :on-change="(file) => handleFileChange('audio_backing_file', file)"
                                :on-remove="() => handleFileRemove('audio_backing_file')"
                                accept="audio/*"
                                class="custom-upload"
                            >
                                <el-button size="small"><el-icon><Headset /></el-icon> 选择音频</el-button>
                            </el-upload>
                            <div v-if="currentFiles.audio_backing_path && !files.audio_backing_file" class="existing-file text-truncate">
                                已存在: {{ isUrl(currentFiles.audio_backing_path) ? '在线链接' : '本地文件' }}
                            </div>
                        </div>
                        <div v-else>
                             <el-input v-model="form.audio_backing_url" placeholder="https://..." clearable />
                        </div>
                    </el-form-item>
                </el-col>
                <el-col :span="8">
                    <el-form-item label="示范音频">
                        <el-radio-group v-model="audioInputType.instrument" size="small" style="margin-bottom: 10px">
                            <el-radio-button label="file">文件上传</el-radio-button>
                            <el-radio-button label="url">在线链接</el-radio-button>
                        </el-radio-group>
                        
                        <div v-if="audioInputType.instrument === 'file'" class="upload-wrapper">
                            <el-upload 
                                action="#" 
                                :auto-upload="false" 
                                :limit="1" 
                                :on-change="(file) => handleFileChange('audio_instrument_file', file)"
                                :on-remove="() => handleFileRemove('audio_instrument_file')"
                                accept="audio/*"
                                class="custom-upload"
                            >
                                <el-button size="small"><el-icon><Headset /></el-icon> 选择音频</el-button>
                            </el-upload>
                            <div v-if="currentFiles.audio_instrument_path && !files.audio_instrument_file" class="existing-file text-truncate">
                                已存在: {{ isUrl(currentFiles.audio_instrument_path) ? '在线链接' : '本地文件' }}
                            </div>
                        </div>
                        <div v-else>
                             <el-input v-model="form.audio_instrument_url" placeholder="https://..." clearable />
                        </div>
                    </el-form-item>
                </el-col>
            </el-row>

            <div class="form-actions">
                <el-button @click="$router.back()" size="large">取 消</el-button>
                <el-button type="primary" @click="submit" :loading="submitting" size="large" class="submit-btn">保 存</el-button>
            </div>
        </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { usePlaylistStore } from '../stores/playlist'
import api from '../api'
import { ElMessage } from 'element-plus'
import { Picture, Document, Headset } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const playlistStore = usePlaylistStore()
const formRef = ref(null)

const isEdit = computed(() => !!route.params.id)
const submitting = ref(false)

const audioInputType = ref({
    original: 'file',
    backing: 'file',
    instrument: 'file'
})

const isUrl = (path) => {
    return path && (path.startsWith('http://') || path.startsWith('https://'))
}

const form = ref({
    title: '',
    playlist_id: null,
    singer: '',
    composer: '',
    lyricist: '',
    transcriber: '',
    notes: '',
    sheet_type: 'file',
    sheet_text: '',
    audio_original_url: '',
    audio_backing_url: '',
    audio_instrument_url: '',
})

const files = ref({
    cover_file: null,
    sheet_file: null,
    audio_original_file: null,
    audio_backing_file: null,
    audio_instrument_file: null,
})

const currentFiles = ref({
    cover_path: '',
    sheet_path: '',
    audio_original_path: '',
    audio_backing_path: '',
    audio_instrument_path: '',
})

const rules = {
    title: [{ required: true, message: '请输入简谱标题', trigger: 'blur' }],
    playlist_id: [{ required: true, message: '请选择所属歌单', trigger: 'change' }],
}

const getImageUrl = (path) => {
    if (!path) return ''
    if (path.startsWith('http://') || path.startsWith('https://')) return path
    return `${api.defaults.baseURL}/static/${path}`
}

const handleFileChange = (key, file) => {
    files.value[key] = file.raw
}

const handleFileRemove = (key) => {
    files.value[key] = null
}

const loadData = async () => {
    if (isEdit.value) {
        try {
            const res = await api.get(`/scores/${route.params.id}`)
            const data = res.data
            form.value = {
                title: data.title,
                playlist_id: data.playlist_id,
                singer: data.singer,
                composer: data.composer,
                lyricist: data.lyricist,
                transcriber: data.transcriber,
                notes: data.notes,
                sheet_type: data.sheet_type || 'file',
                sheet_text: data.sheet_text || '',
                audio_original_url: '',
                audio_backing_url: '',
                audio_instrument_url: '',
            }
            
            if (isUrl(data.audio_original_path)) {
                form.value.audio_original_url = data.audio_original_path
                audioInputType.value.original = 'url'
            }
            if (isUrl(data.audio_backing_path)) {
                form.value.audio_backing_url = data.audio_backing_path
                audioInputType.value.backing = 'url'
            }
            if (isUrl(data.audio_instrument_path)) {
                form.value.audio_instrument_url = data.audio_instrument_path
                audioInputType.value.instrument = 'url'
            }

            currentFiles.value = {
                cover_path: data.cover_path,
                sheet_path: data.sheet_path,
                audio_original_path: data.audio_original_path,
                audio_backing_path: data.audio_backing_path,
                audio_instrument_path: data.audio_instrument_path,
            }
        } catch (e) {
            ElMessage.error('加载失败')
        }
    } else {
        if (route.query.playlistId) {
            form.value.playlist_id = parseInt(route.query.playlistId)
        }
    }
}

const submit = async () => {
    if (!formRef.value) return
    await formRef.value.validate(async (valid) => {
        if (valid) {
            submitting.value = true
            const formData = new FormData()
            
            // Append fields
            Object.keys(form.value).forEach(key => {
                // Special handling for audio urls: only send if mode is 'url'
                if (['audio_original_url', 'audio_backing_url', 'audio_instrument_url'].includes(key)) {
                    const typeKey = key.replace('audio_', '').replace('_url', '')
                    if (audioInputType.value[typeKey] === 'url') {
                        formData.append(key, form.value[key])
                    }
                    return
                }

                if (form.value[key] !== null && form.value[key] !== undefined) {
                    formData.append(key, form.value[key])
                }
            })
            
            // Append files
            Object.keys(files.value).forEach(key => {
                // Special handling: only send audio file if mode is 'file'
                if (['audio_original_file', 'audio_backing_file', 'audio_instrument_file'].includes(key)) {
                    const typeKey = key.replace('audio_', '').replace('_file', '')
                    if (audioInputType.value[typeKey] === 'file' && files.value[key]) {
                        formData.append(key, files.value[key])
                    }
                    return
                }

                if (files.value[key]) {
                    formData.append(key, files.value[key])
                }
            })
            
            try {
                if (isEdit.value) {
                    await api.put(`/scores/${route.params.id}`, formData)
                    ElMessage.success('保存成功')
                } else {
                    await api.post('/scores', formData)
                    ElMessage.success('创建成功')
                }
                router.back()
            } catch (e) {
                console.error(e)
                ElMessage.error('保存失败')
            } finally {
                submitting.value = false
            }
        }
    })
}

onMounted(() => {
    playlistStore.fetchPlaylists()
    loadData()
})
</script>

<style scoped>
.edit-page {
    padding: 30px 40px;
    max-width: 1000px;
    margin: 0 auto;
}
.header {
    margin-bottom: 30px;
}
.page-title {
    font-size: 24px;
    color: #303133;
    margin: 0;
}
.form-card {
    border-radius: 8px;
    border: 1px solid #ebeef5;
    box-shadow: 0 2px 12px 0 rgba(0,0,0,0.05);
}
.section-divider {
    font-size: 16px;
    font-weight: 600;
    color: #303133;
    margin: 30px 0 20px;
    padding-bottom: 10px;
    border-bottom: 1px solid #eee;
}
.upload-wrapper {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
}
.existing-file {
    margin-top: 8px;
    font-size: 13px;
    color: #909399;
}
.link {
    color: var(--el-color-primary);
    text-decoration: none;
}
.link:hover {
    text-decoration: underline;
}
.text-truncate {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    max-width: 100%;
}
.form-actions {
    margin-top: 40px;
    display: flex;
    justify-content: flex-end;
    gap: 15px;
}
.submit-btn {
    min-width: 120px;
}
</style>
