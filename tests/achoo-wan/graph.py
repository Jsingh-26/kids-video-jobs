def graph(start, end, prompt, negative, width, height, length, seed, steps=4, split=2, shift=8.0,
          high='Wan2.2-I2V-A14B-HighNoise-Q4_K_M.gguf', low='Wan2.2-I2V-A14B-LowNoise-Q4_K_M.gguf',
          lora_high='wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors',
          lora_low='wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors',
          te='umt5_xxl_fp8_e4m3fn_scaled.safetensors', vae='wan_2.1_vae.safetensors', prefix='achoo'):
    """ComfyUI API graph: Wan 2.2 14B image-to-video from a first and a last frame, GGUF Q4 + 4-step lightx2v LoRAs."""
    return {
        '1': {'class_type': 'UnetLoaderGGUF', 'inputs': {'unet_name': high}},
        '2': {'class_type': 'UnetLoaderGGUF', 'inputs': {'unet_name': low}},
        '3': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['1', 0], 'lora_name': lora_high, 'strength_model': 1.0}},
        '4': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['2', 0], 'lora_name': lora_low, 'strength_model': 1.0}},
        '5': {'class_type': 'ModelSamplingSD3', 'inputs': {'model': ['3', 0], 'shift': shift}},
        '6': {'class_type': 'ModelSamplingSD3', 'inputs': {'model': ['4', 0], 'shift': shift}},
        '7': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': te, 'type': 'wan'}},
        '8': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['7', 0], 'text': prompt}},
        '9': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['7', 0], 'text': negative}},
        '10': {'class_type': 'VAELoader', 'inputs': {'vae_name': vae}},
        '11': {'class_type': 'LoadImage', 'inputs': {'image': start}},
        '12': {'class_type': 'LoadImage', 'inputs': {'image': end}},
        '13': {'class_type': 'WanFirstLastFrameToVideo', 'inputs': {
            'positive': ['8', 0], 'negative': ['9', 0], 'vae': ['10', 0], 'width': width, 'height': height,
            'length': length, 'batch_size': 1, 'start_image': ['11', 0], 'end_image': ['12', 0]}},
        '14': {'class_type': 'KSamplerAdvanced', 'inputs': {
            'model': ['5', 0], 'add_noise': 'enable', 'noise_seed': seed, 'steps': steps, 'cfg': 1.0,
            'sampler_name': 'euler', 'scheduler': 'simple', 'positive': ['13', 0], 'negative': ['13', 1],
            'latent_image': ['13', 2], 'start_at_step': 0, 'end_at_step': split, 'return_with_leftover_noise': 'enable'}},
        '15': {'class_type': 'KSamplerAdvanced', 'inputs': {
            'model': ['6', 0], 'add_noise': 'disable', 'noise_seed': seed, 'steps': steps, 'cfg': 1.0,
            'sampler_name': 'euler', 'scheduler': 'simple', 'positive': ['13', 0], 'negative': ['13', 1],
            'latent_image': ['14', 0], 'start_at_step': split, 'end_at_step': 10000, 'return_with_leftover_noise': 'disable'}},
        '16': {'class_type': 'VAEDecodeTiled', 'inputs': {'samples': ['15', 0], 'vae': ['10', 0], 'tile_size': 512,
                                                           'overlap': 64, 'temporal_size': 64, 'temporal_overlap': 8}},
        '17': {'class_type': 'SaveImage', 'inputs': {'images': ['16', 0], 'filename_prefix': prefix}},
    }
