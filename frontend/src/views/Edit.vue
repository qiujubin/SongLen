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
                            <el-button
                                type="success"
                                plain
                                size="small"
                                style="margin-left: 10px;"
                                @click="openCoverSearch"
                                :disabled="!form.title"
                            >
                                <el-icon><Search /></el-icon> 自动获取封面
                            </el-button>
                            <div v-if="currentFiles.cover_path" class="existing-file">
                                已存在: <a :href="getImageUrl(currentFiles.cover_path)" target="_blank" class="link">查看封面</a>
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

    <!-- 封面搜索对话框 -->
    <el-dialog v-model="showCoverSearchDialog" title="自动获取封面" width="600px" destroy-on-close>
        <div v-if="searchResults.length > 0" class="search-results">
            <div class="results-header">
                <h4>找到以下歌曲，请选择封面：</h4>
            </div>
            <div v-for="(result, index) in searchResults" :key="index" class="result-item">
                <div class="result-cover">
                    <img
                        v-if="result.cover_url"
                        :src="result.cover_url"
                        :alt="result.song_name"
                        @error="handleImageError"
                        class="cover-image"
                    />
                    <div v-else class="cover-placeholder">
                        <el-icon><Picture /></el-icon>
                        <div class="cover-text">无封面</div>
                    </div>
                </div>
                <div class="result-info">
                    <div class="song-name">{{ result.song_name }}</div>
                    <div class="artist">{{ result.artist }}</div>
                    <div class="album">专辑: {{ result.album }}</div>
                </div>
                <div class="result-actions">
                    <el-button
                        v-if="result.cover_url"
                        type="primary"
                        size="small"
                        @click="selectCover(result.cover_url)"
                        :loading="downloadLoading"
                    >
                        选择此封面
                    </el-button>
                    <el-button
                        v-else
                        type="info"
                        size="small"
                        disabled
                    >
                        无封面可用
                    </el-button>
                </div>
            </div>
        </div>

        <div v-else-if="searchLoading" class="loading-state">
            <el-icon class="is-loading"><Loading /></el-icon>
            <p>正在搜索封面...</p>
        </div>

        <div v-else class="no-results">
            <el-empty description="未找到相关歌曲封面" :image-size="100">
                <el-button type="primary" @click="showCoverSearchDialog = false">关闭</el-button>
            </el-empty>
        </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { usePlaylistStore } from '../stores/playlist'
import api from '../api'
import { ElMessage } from 'element-plus'
import { Picture, Document, Headset, Search, Link, Loading } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const playlistStore = usePlaylistStore()
const formRef = ref(null)

const isEdit = computed(() => !!route.params.id)
const submitting = ref(false)

// 封面搜索相关
const showCoverSearchDialog = ref(false)
const searchResults = ref([])
const searchLoading = ref(false)
const downloadLoading = ref(false)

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

            // 处理已下载的封面路径
            if (currentFiles.value.cover_path && !files.value.cover_file) {
                formData.append('cover_path', currentFiles.value.cover_path)
                console.log('[DEBUG] 添加封面路径到表单:', currentFiles.value.cover_path)
            }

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

                // 提供更具体的错误消息
                let errorMessage = '保存失败'

                if (e.response) {
                    const status = e.response.status
                    const data = e.response.data

                    if (status === 400) {
                        // 验证错误
                        if (data.detail && typeof data.detail === 'string') {
                            errorMessage = data.detail
                        } else {
                            errorMessage = '数据格式错误，请检查输入内容'
                        }
                    } else if (status === 404) {
                        errorMessage = isEdit.value ? '歌曲不存在或已被删除' : '播放列表不存在'
                    } else if (status === 413) {
                        errorMessage = '文件过大，请选择较小的文件'
                    } else if (status === 422) {
                        errorMessage = '数据验证失败，请检查必填字段'
                    } else if (status >= 500) {
                        errorMessage = '服务器错误，请稍后重试'
                    }
                } else if (e.request) {
                    errorMessage = '网络连接失败，请检查网络连接'
                } else if (e.code === 'ECONNABORTED') {
                    errorMessage = '请求超时，请稍后重试'
                }

                ElMessage.error(errorMessage)
            } finally {
                submitting.value = false
            }
        }
    })
}

// 搜索网易云音乐封面
const searchCovers = async (songName = null) => {
    const searchTerm = songName || form.value.title
    if (!searchTerm || !searchTerm.trim()) {
        ElMessage.warning('请先输入歌曲标题')
        showCoverSearchDialog.value = false
        return
    }

    searchLoading.value = true
    searchResults.value = []

    try {
        const response = await api.get('/search/netease-cover', {
            params: { song_name: searchTerm.trim() }
        })

        if (response.data.success) {
            searchResults.value = response.data.results

            // 显示搜索结果信息
            if (response.data.message) {
                if (response.data.has_covers) {
                    ElMessage.success(response.data.message)
                } else {
                    ElMessage.info(response.data.message)
                }
            }

            if (searchResults.value.length === 0) {
                ElMessage.info('未找到相关歌曲')
            }
        } else {
            ElMessage.error(response.data.message || '搜索失败')
        }
    } catch (error) {
        console.error('搜索封面失败:', error)

        // 提供更具体的错误消息
        let errorMessage = '搜索失败，请稍后重试'

        if (error.response) {
            const status = error.response.status
            if (status === 400) {
                errorMessage = '搜索参数无效，请检查歌曲名称'
            } else if (status === 429) {
                errorMessage = '搜索请求过于频繁，请稍后再试'
            } else if (status >= 500) {
                errorMessage = '搜索服务暂时不可用，请稍后重试'
            }
        } else if (error.request) {
            errorMessage = '网络连接失败，请检查网络连接'
        }

        ElMessage.error(errorMessage)
    } finally {
        searchLoading.value = false
    }
}

// 打开封面搜索对话框时自动搜索
const openCoverSearch = () => {
    if (!form.value.title || !form.value.title.trim()) {
        ElMessage.warning('请先输入歌曲标题')
        return
    }

    showCoverSearchDialog.value = true
    searchCovers()
}

// 选择封面
const selectCover = async (coverUrl) => {
    if (!coverUrl || !coverUrl.trim()) {
        ElMessage.warning('请输入有效的封面URL')
        return
    }

    console.log('[DEBUG] 开始下载封面:', coverUrl)
    downloadLoading.value = true

    try {
        const response = await api.post('/download-cover', {
            cover_url: coverUrl.trim()
        })

        console.log('[DEBUG] 后端响应:', response.data)

        if (response.data.success) {
            // Update current files state with the downloaded cover path
            currentFiles.value.cover_path = response.data.cover_path

            // Clear any uploaded file to avoid conflicts (Requirements 1.3)
            files.value.cover_file = null

            console.log('[DEBUG] 封面路径已设置:', response.data.cover_path)
            console.log('[DEBUG] 已清除上传的封面文件以避免冲突')

            ElMessage.success('封面获取成功')
            showCoverSearchDialog.value = false
        } else {
            console.log('[DEBUG] 后端返回失败:', response.data.message)
            ElMessage.error(response.data.message || '下载封面失败')
        }
    } catch (error) {
        console.error('[DEBUG] 请求异常:', error)
        console.error('[DEBUG] 错误详情:', error.response?.data)

        // 提供更具体的错误消息
        let errorMessage = '下载失败，请稍后重试'

        if (error.response) {
            // 服务器返回了错误响应
            const status = error.response.status
            if (status === 400) {
                errorMessage = '封面URL格式无效，请检查链接'
            } else if (status === 404) {
                errorMessage = '封面资源不存在，请尝试其他封面'
            } else if (status === 500) {
                errorMessage = '服务器内部错误，请稍后重试'
            } else if (status >= 400 && status < 500) {
                errorMessage = '请求参数错误，请检查封面链接'
            } else if (status >= 500) {
                errorMessage = '服务器暂时不可用，请稍后重试'
            }
        } else if (error.request) {
            // 网络连接问题
            errorMessage = '网络连接失败，请检查网络连接后重试'
        } else if (error.code === 'ECONNABORTED') {
            // 请求超时
            errorMessage = '下载超时，请稍后重试'
        }

        ElMessage.error(errorMessage)
    } finally {
        downloadLoading.value = false
    }
}

// 处理图片加载错误
const handleImageError = (event) => {
    event.target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgZmlsbD0iI2Y1ZjVmNSIvPjx0ZXh0IHg9IjUwIiB5PSI1MCIgZm9udC1mYW1pbHk9IkFyaWFsLCBzYW5zLXNlcmlmIiBmb250LXNpemU9IjEyIiBmaWxsPSIjOTk5IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkeT0iLjNlbSI+5Zu+54mH5Yqg6L295aSx6LSlPC90ZXh0Pjwvc3ZnPg=='
}

onMounted(() => {
    playlistStore.fetchPlaylists()
    loadData()

    // 如果有歌曲标题，自动设置搜索关键词
    if (form.value.title) {
        searchKeyword.value = form.value.title
    }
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

/* 封面搜索对话框样式 */
.search-results {
    max-height: 400px;
    overflow-y: auto;
}

.result-item {
    display: flex;
    align-items: center;
    padding: 15px;
    border: 1px solid #ebeef5;
    border-radius: 8px;
    margin-bottom: 10px;
    transition: all 0.3s ease;
}

.result-item:hover {
    border-color: #409EFF;
    box-shadow: 0 2px 8px rgba(64, 158, 255, 0.1);
}

.result-cover {
    width: 80px;
    height: 80px;
    margin-right: 15px;
    border-radius: 6px;
    overflow: hidden;
    flex-shrink: 0;
}

.result-cover img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.cover-image {
    border-radius: 6px;
}

.cover-placeholder {
    width: 100%;
    height: 100%;
    background: #f5f7fa;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: #909399;
    font-size: 12px;
    border-radius: 6px;
}

.cover-placeholder .el-icon {
    font-size: 24px;
    margin-bottom: 4px;
}

.cover-text {
    font-size: 10px;
}

.result-info {
    flex: 1;
    min-width: 0;
}

.song-name {
    font-size: 16px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 5px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.artist {
    font-size: 14px;
    color: #606266;
    margin-bottom: 3px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.album {
    font-size: 12px;
    color: #909399;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    margin-bottom: 5px;
}

.netease-link {
    font-size: 12px;
}

.netease-link .link {
    color: #409EFF;
    text-decoration: none;
    display: inline-flex;
    align-items: center;
    gap: 4px;
}

.netease-link .link:hover {
    text-decoration: underline;
}

.result-actions {
    margin-left: 15px;
    flex-shrink: 0;
}

.no-results {
    text-align: center;
    padding: 40px 20px;
}

.loading-state {
    text-align: center;
    padding: 40px 20px;
    color: #606266;
}

.loading-state .el-icon {
    font-size: 24px;
    margin-bottom: 10px;
}

.results-header {
    margin-bottom: 20px;
}

.results-header h4 {
    margin: 0;
    color: #303133;
    font-size: 16px;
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
