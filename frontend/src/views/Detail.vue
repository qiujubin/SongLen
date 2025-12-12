<template>
  <div class="detail-page" v-loading="loading">
    <div v-if="score" class="score-container">
      <div class="header">
        <h1>{{ score.title }}</h1>
        <el-button @click="$router.push(`/score/edit/${score.id}`)">Edit</el-button>
      </div>

      <div class="main-layout">
        <!-- Left: Sheet Music -->
        <div class="sheet-section">
           <div class="sheet-viewer">
               <el-image 
                 v-if="score.sheet_path" 
                 :src="getImageUrl(score.sheet_path)" 
                 :preview-src-list="[getImageUrl(score.sheet_path)]"
                 fit="contain"
                 class="sheet-img"
               />
               <el-empty v-else description="No sheet music uploaded" />
           </div>
        </div>

        <!-- Right: Info & Player -->
        <div class="info-section">
            <el-card class="info-card">
                <template #header>
                    <div class="card-header">
                        <span>Information</span>
                    </div>
                </template>
                <p><strong>Singer:</strong> {{ score.singer || '-' }}</p>
                <p><strong>Composer:</strong> {{ score.composer || '-' }}</p>
                <p><strong>Lyricist:</strong> {{ score.lyricist || '-' }}</p>
                <p><strong>Notes:</strong></p>
                <div class="notes">{{ score.notes || 'No notes' }}</div>
            </el-card>

            <el-card class="player-card">
                <template #header>
                    <div class="card-header">
                        <span>Player</span>
                    </div>
                </template>
                
                <div class="track-selector">
                    <el-radio-group v-model="currentTrackType" size="small">
                        <el-radio-button label="original" :disabled="!score.audio_original_path">Original</el-radio-button>
                        <el-radio-button label="backing" :disabled="!score.audio_backing_path">Backing</el-radio-button>
                        <el-radio-button label="instrument" :disabled="!score.audio_instrument_path">Instrument</el-radio-button>
                    </el-radio-group>
                </div>

                <audio 
                    ref="audioRef" 
                    :src="currentAudioUrl" 
                    controls 
                    class="audio-element"
                    @timeupdate="checkLoop"
                    @loadedmetadata="onAudioLoaded"
                ></audio>

                <div class="playback-controls">
                    <div class="control-group">
                        <span>Speed:</span>
                        <el-select v-model="playbackRate" size="small" style="width: 80px" @change="updateRate">
                            <el-option label="0.5x" :value="0.5" />
                            <el-option label="0.75x" :value="0.75" />
                            <el-option label="1.0x" :value="1.0" />
                            <el-option label="1.25x" :value="1.25" />
                            <el-option label="1.5x" :value="1.5" />
                        </el-select>
                    </div>
                    
                    <div class="control-group">
                        <el-button size="small" @click="setLoopPoint('A')" :type="loopA !== null ? 'primary' : ''">Set A</el-button>
                        <el-button size="small" @click="setLoopPoint('B')" :type="loopB !== null ? 'primary' : ''">Set B</el-button>
                        <el-button size="small" @click="clearLoop">Clear Loop</el-button>
                    </div>
                    <div v-if="loopA !== null || loopB !== null" class="loop-status">
                        Loop: {{ formatTime(loopA) }} - {{ formatTime(loopB) }}
                    </div>
                </div>
            </el-card>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api'

const route = useRoute()
const score = ref(null)
const loading = ref(true)
const audioRef = ref(null)

// Player State
const currentTrackType = ref('original')
const playbackRate = ref(1.0)
const loopA = ref(null)
const loopB = ref(null)

const getImageUrl = (path) => path ? `http://localhost:8000/static/${path}` : ''

const currentAudioUrl = computed(() => {
    if (!score.value) return ''
    if (currentTrackType.value === 'original') return getImageUrl(score.value.audio_original_path)
    if (currentTrackType.value === 'backing') return getImageUrl(score.value.audio_backing_path)
    if (currentTrackType.value === 'instrument') return getImageUrl(score.value.audio_instrument_path)
    return ''
})

const fetchScore = async () => {
    loading.value = true
    try {
        const response = await api.get(`/scores/${route.params.id}`)
        score.value = response.data
        
        // Auto-select first available track
        if (score.value.audio_original_path) currentTrackType.value = 'original'
        else if (score.value.audio_backing_path) currentTrackType.value = 'backing'
        else if (score.value.audio_instrument_path) currentTrackType.value = 'instrument'
        
        // Register view
        api.post(`/scores/${route.params.id}/view`)
    } catch (error) {
        console.error(error)
    } finally {
        loading.value = false
    }
}

// Player Logic
const updateRate = () => {
    if (audioRef.value) {
        audioRef.value.playbackRate = playbackRate.value
    }
}

const onAudioLoaded = () => {
    updateRate()
}

const setLoopPoint = (point) => {
    if (!audioRef.value) return
    if (point === 'A') {
        loopA.value = audioRef.value.currentTime
    } else {
        loopB.value = audioRef.value.currentTime
    }
}

const clearLoop = () => {
    loopA.value = null
    loopB.value = null
}

const checkLoop = () => {
    if (loopA.value !== null && loopB.value !== null && audioRef.value) {
        if (audioRef.value.currentTime >= loopB.value) {
            audioRef.value.currentTime = loopA.value
        }
    }
}

const formatTime = (seconds) => {
    if (seconds === null) return '--'
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
}

watch(currentTrackType, () => {
    // Maintain playback position when switching tracks?
    // Usually desired for practice.
    const currentTime = audioRef.value ? audioRef.value.currentTime : 0
    const wasPlaying = audioRef.value ? !audioRef.value.paused : false
    
    // Wait for DOM update
    setTimeout(() => {
        if (audioRef.value) {
            audioRef.value.currentTime = currentTime
            audioRef.value.playbackRate = playbackRate.value
            if (wasPlaying) audioRef.value.play()
        }
    }, 100)
})

onMounted(() => {
    fetchScore()
})
</script>

<style scoped>
.detail-page {
    height: 100%;
    display: flex;
    flex-direction: column;
}
.score-container {
    height: 100%;
    display: flex;
    flex-direction: column;
    padding: 20px;
    box-sizing: border-box;
}
.header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}
.main-layout {
    display: flex;
    flex: 1;
    gap: 20px;
    min-height: 0; /* Important for flex scrolling */
}
.sheet-section {
    flex: 2;
    background: #f5f7fa;
    border-radius: 4px;
    overflow: auto;
    display: flex;
    justify-content: center;
    padding: 20px;
}
.sheet-viewer {
    width: 100%;
    max-width: 1000px;
}
.sheet-img {
    width: 100%;
    display: block;
}
.info-section {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 20px;
    overflow-y: auto;
}
.info-card, .player-card {
    margin-bottom: 0;
}
.audio-element {
    width: 100%;
    margin-top: 10px;
}
.track-selector {
    margin-bottom: 10px;
    display: flex;
    justify-content: center;
}
.playback-controls {
    margin-top: 15px;
    display: flex;
    flex-direction: column;
    gap: 10px;
}
.control-group {
    display: flex;
    align-items: center;
    gap: 10px;
}
.loop-status {
    font-size: 12px;
    color: #666;
    text-align: center;
}
.notes {
    white-space: pre-wrap;
    color: #666;
}
</style>
