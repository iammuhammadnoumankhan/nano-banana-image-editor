function imageEditor() {
    return {
        darkMode: true,
        apiStatus: 'Connecting...',
        currentMode: 'generate',
        prompt: '',
        selectedFiles: [],
        results: [],
        isProcessing: false,
        progress: 0,
        progressMessage: '',
        preserveIdentity: true,
        outputCount: 1,
        comparisonResult: {},
        
        modes: [
            { id: 'generate', name: 'Generate', icon: 'fas fa-magic', action: 'Generate' },
            { id: 'edit', name: 'Edit', icon: 'fas fa-paint-brush', action: 'Edit' },
            { id: 'blend', name: 'Blend', icon: 'fas fa-layer-group', action: 'Blend' },
            { id: 'compare', name: 'Compare', icon: 'fas fa-balance-scale', action: 'Compare' },
            { id: 'style-transfer', name: 'Style Transfer', icon: 'fas fa-palette', action: 'Transfer' }
        ],
        
        quickPrompts: {
            generate: [
                'A serene mountain landscape at sunset',
                'Cyberpunk city street at night',
                'Fantasy dragon breathing fire'
            ],
            edit: [
                'Add dramatic lighting',
                'Change to winter season',
                'Make it look like a painting'
            ],
            blend: [
                'Merge these images seamlessly',
                'Create a mashup of these styles',
                'Combine elements naturally'
            ],
            'style-transfer': [
                'Apply artistic style',
                'Make it look like a watercolor',
                'Transfer the color palette'
            ]
        },
        
        async init() {
            this.checkAPIStatus();
            setInterval(() => this.checkAPIStatus(), 30000);
            
            // Load saved preferences
            const saved = localStorage.getItem('nano-banana-preferences');
            if (saved) {
                const prefs = JSON.parse(saved);
                this.darkMode = prefs.darkMode ?? true;
                this.currentMode = prefs.currentMode ?? 'generate';
            }
            
            this.applyDarkMode();
        },
        
        async checkAPIStatus() {
            try {
                const response = await fetch('/health');
                this.apiStatus = response.ok ? 'Connected' : 'Error';
            } catch {
                this.apiStatus = 'Offline';
            }
        },
        
        toggleDarkMode() {
            this.darkMode = !this.darkMode;
            this.applyDarkMode();
            this.savePreferences();
        },
        
        applyDarkMode() {
            if (this.darkMode) {
                document.documentElement.classList.add('dark');
            } else {
                document.documentElement.classList.remove('dark');
            }
        },
        
        savePreferences() {
            localStorage.setItem('nano-banana-preferences', JSON.stringify({
                darkMode: this.darkMode,
                currentMode: this.currentMode
            }));
        },
        
        handleDrop(e) {
            const files = Array.from(e.dataTransfer.files);
            this.handleFiles(files);
        },
        
        handleFileSelect(e) {
            const files = Array.from(e.target.files);
            this.handleFiles(files);
        },
        
        handleFiles(files) {
            const maxFiles = this.currentMode === 'compare' ? 2 : 
                           this.currentMode === 'style-transfer' ? 2 : 10;
            
            if (this.selectedFiles.length + files.length > maxFiles) {
                alert(`Maximum ${maxFiles} files allowed for ${this.currentMode}`);
                return;
            }
            
            files.forEach(file => {
                if (file.type.startsWith('image/')) {
                    const reader = new FileReader();
                    reader.onload = (e) => {
                        this.selectedFiles.push({
                            file,
                            preview: e.target.result,
                            name: file.name
                        });
                    };
                    reader.readAsDataURL(file);
                }
            });
        },
        
        removeFile(index) {
            this.selectedFiles.splice(index, 1);
        },
        
        async processImage() {
            if (this.isProcessing) return;
            
            this.isProcessing = true;
            this.progress = 0;
            this.results = [];
            
            try {
                const formData = new FormData();
                
                // Add prompt
                formData.append('prompt', this.prompt);
                
                // Handle different modes
                switch (this.currentMode) {
                    case 'generate':
                        formData.append('count', this.outputCount);
                        await this.uploadToEndpoint('/generate', formData);
                        break;
                        
                    case 'edit':
                        if (this.selectedFiles.length > 0) {
                            formData.append('image', this.selectedFiles[0].file);
                            formData.append('preserve_identity', this.preserveIdentity);
                            await this.uploadToEndpoint('/edit', formData);
                        }
                        break;
                        
                    case 'blend':
                        if (this.selectedFiles.length > 0) {
                            formData.append('base_image', this.selectedFiles[0].file);
                            for (let i = 1; i < this.selectedFiles.length; i++) {
                                formData.append('reference_images', this.selectedFiles[i].file);
                            }
                            await this.uploadToEndpoint('/blend', formData);
                        }
                        break;
                        
                    case 'compare':
                        if (this.selectedFiles.length === 2) {
                            formData.append('image1', this.selectedFiles[0].file);
                            formData.append('image2', this.selectedFiles[1].file);
                            await this.uploadToEndpoint('/compare', formData, true);
                        }
                        break;
                        
                    case 'style-transfer':
                        if (this.selectedFiles.length === 2) {
                            formData.append('content_image', this.selectedFiles[0].file);
                            formData.append('style_image', this.selectedFiles[1].file);
                            await this.uploadToEndpoint('/style-transfer', formData);
                        }
                        break;
                }
                
            } catch (error) {
                console.error('Error:', error);
                alert('Error processing image: ' + error.message);
            } finally {
                this.isProcessing = false;
            }
        },
        
        async uploadToEndpoint(endpoint, formData, isCompare = false) {
            const xhr = new XMLHttpRequest();
            
            // Track progress
            xhr.upload.addEventListener('progress', (e) => {
                if (e.lengthComputable) {
                    this.progress = (e.loaded / e.total) * 100;
                    this.progressMessage = `Uploading... ${Math.round(this.progress)}%`;
                }
            });
            
            xhr.addEventListener('load', async () => {
                if (xhr.status === 200) {
                    const response = JSON.parse(xhr.responseText);
                    
                    if (isCompare && this.currentMode === 'compare') {
                        this.comparisonResult = response.comparison;
                    } else if (response.output_paths) {
                        for (const path of response.output_paths) {
                            this.results.push({
                                url: `/download/${path.split('/').pop()}`,
                                originalName: path
                            });
                        }
                    }
                } else {
                    throw new Error(xhr.responseText);
                }
            });
            
            xhr.open('POST', endpoint);
            xhr.send(formData);
            
            await new Promise((resolve, reject) => {
                xhr.onload = resolve;
                xhr.onerror = reject;
            });
        },
        
        async downloadImage(url) {
            const a = document.createElement('a');
            a.href = url;
            a.download = `nano-banana-${Date.now()}.png`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
        },
        
        useAsInput(url) {
            // This would require CORS-enabled images for cross-origin
            alert('Feature coming soon: Use result as new input');
        }
    };
}