<template>
  <div class="edit-page">
    <div class="header">
      <h2>{{ isEdit ? 'Edit Score' : 'Create New Score' }}</h2>
    </div>
    
    <el-card>
        <el-form ref="formRef" :model="form" label-width="140px" :rules="rules">
            <el-row :gutter="20">
                <el-col :span="12">
                    <el-form-item label="Title" prop="title">
                        <el-input v-model="form.title" />
                    </el-form-item>
                </el-col>
                <el-col :span="12">
                    <el-form-item label="Playlist" prop="playlist_id">
                        <el-select v-model="form.playlist_id" placeholder="Select Playlist">
                            <el-option v-for="p in playlistStore.playlists" :key="p.id" :label="p.name" :value="p.id" />
                        </el-select>
                    </el-form-item>
                </el-col>
            </el-row>

            <el-row :gutter="20">
                <el-col :span="12">
                    <el-form-item label="Singer">
                        <el-input v-model="form.singer" />
                    </el-form-item>
                </el-col>
                <el-col :span="12">
                    <el-form-item label="Composer">
                        <el-input v-model="form.composer" />
                    </el-form-item>
                </el-col>
            </el-row>

            <el-row :gutter="20">
                <el-col :span="12">
                    <el-form-item label="Lyricist">
                        <el-input v-model="form.lyricist" />
                    </el-form-item>
                </el-col>
                <el-col :span="12">
                    <el-form-item label="Transcriber">
                        <el-input v-model="form.transcriber" />
                    </el-form-item>
                </el-col>
            </el-row>

            <el-form-item label="Notes">
                <el-input v-model="form.notes" type="textarea" :rows="3" />
            </el-form-item>

            <el-divider content-position="left">Files</el-divider>

            <el-form-item label="Cover Image">
                <el-upload 
                    action="#" 
                    :auto-upload="false" 
                    :limit="1" 
                    :on-change="(file) => handleFileChange('cover_file', file)"
                    :on-remove="() => handleFileRemove('cover_file')"
                    list-type="picture"
                >
                    <el-button type="primary">Select Cover</el-button>
                </el-upload>
                <div v-if="currentFiles.cover_path" class="existing-file">
                    Current: <a :href="getImageUrl(currentFiles.cover_path)" target="_blank">View</a>
                </div>
            </el-form-item>

            <el-form-item label="Sheet Music">
                <el-upload 
                    action="#" 
                    :auto-upload="false" 
                    :limit="1" 
                    :on-change="(file) => handleFileChange('sheet_file', file)"
                    :on-remove="() => handleFileRemove('sheet_file')"
                >
                    <el-button type="primary">Select Sheet (Image/PDF)</el-button>
                </el-upload>
                <div v-if="currentFiles.sheet_path" class="existing-file">
                    Current: <a :href="getImageUrl(currentFiles.sheet_path)" target="_blank">View</a>
                </div>
            </el-form-item>

            <el-form-item label="Original Audio">
                <el-upload 
                    action="#" 
                    :auto-upload="false" 
                    :limit="1" 
                    :on-change="(file) => handleFileChange('audio_original_file', file)"
                    :on-remove="() => handleFileRemove('audio_original_file')"
                    accept="audio/*"
                >
                    <el-button>Select Audio</el-button>
                </el-upload>
                <div v-if="currentFiles.audio_original_path" class="existing-file">
                    Current: {{ currentFiles.audio_original_path }}
                </div>
            </el-form-item>

            <el-form-item label="Backing Track">
                <el-upload 
                    action="#" 
                    :auto-upload="false" 
                    :limit="1" 
                    :on-change="(file) => handleFileChange('audio_backing_file', file)"
                    :on-remove="() => handleFileRemove('audio_backing_file')"
                    accept="audio/*"
                >
                    <el-button>Select Audio</el-button>
                </el-upload>
                <div v-if="currentFiles.audio_backing_path" class="existing-file">
                    Current: {{ currentFiles.audio_backing_path }}
                </div>
            </el-form-item>

            <el-form-item label="Instrument/Demo">
                <el-upload 
                    action="#" 
                    :auto-upload="false" 
                    :limit="1" 
                    :on-change="(file) => handleFileChange('audio_instrument_file', file)"
                    :on-remove="() => handleFileRemove('audio_instrument_file')"
                    accept="audio/*"
                >
                    <el-button>Select Audio</el-button>
                </el-upload>
                <div v-if="currentFiles.audio_instrument_path" class="existing-file">
                    Current: {{ currentFiles.audio_instrument_path }}
                </div>
            </el-form-item>

            <el-form-item>
                <el-button type="primary" @click="submit" :loading="submitting">Save Score</el-button>
                <el-button @click="$router.back()">Cancel</el-button>
            </el-form-item>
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

const route = useRoute()
const router = useRouter()
const playlistStore = usePlaylistStore()
const formRef = ref(null)

const isEdit = computed(() => !!route.params.id)
const submitting = ref(false)

const form = ref({
    title: '',
    playlist_id: null,
    singer: '',
    composer: '',
    lyricist: '',
    transcriber: '',
    notes: '',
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
    title: [{ required: true, message: 'Please enter title', trigger: 'blur' }],
    playlist_id: [{ required: true, message: 'Please select playlist', trigger: 'change' }],
}

const getImageUrl = (path) => path ? `http://localhost:8000/static/${path}` : ''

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
            }
            currentFiles.value = {
                cover_path: data.cover_path,
                sheet_path: data.sheet_path,
                audio_original_path: data.audio_original_path,
                audio_backing_path: data.audio_backing_path,
                audio_instrument_path: data.audio_instrument_path,
            }
        } catch (e) {
            ElMessage.error('Failed to load score')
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
                if (form.value[key] !== null && form.value[key] !== undefined) {
                    formData.append(key, form.value[key])
                }
            })
            
            // Append files
            Object.keys(files.value).forEach(key => {
                if (files.value[key]) {
                    formData.append(key, files.value[key])
                }
            })
            
            try {
                if (isEdit.value) {
                    await api.put(`/scores/${route.params.id}`, formData)
                    ElMessage.success('Score updated')
                } else {
                    await api.post('/scores', formData)
                    ElMessage.success('Score created')
                }
                router.back()
            } catch (e) {
                console.error(e)
                ElMessage.error('Failed to save score')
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
    padding: 20px;
    max-width: 800px;
    margin: 0 auto;
}
.existing-file {
    margin-top: 5px;
    font-size: 12px;
    color: #666;
}
</style>
