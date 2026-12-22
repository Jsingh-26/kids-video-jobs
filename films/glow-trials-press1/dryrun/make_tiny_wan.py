"""Dry run only: save a tiny random Wan 2.2 TI2V-shaped pipeline (48-channel latents, 16x spatial VAE with patch 2,
first-frame conditioning) so wan_clips.py can run end to end on a CPU without downloading the real model.
usage: make_tiny_wan.py OUT_DIR"""
import sys
import torch
from tokenizers import Tokenizer, models, pre_tokenizers
from transformers import PreTrainedTokenizerFast, UMT5Config, UMT5EncoderModel
from diffusers import AutoencoderKLWan, UniPCMultistepScheduler, WanImageToVideoPipeline, WanTransformer3DModel

out = sys.argv[1]
torch.manual_seed(0)
words = ['<pad>', '</s>', '<unk>'] + 'a wooden bronze age sailing ship with one large square sail glides across the open sea at dusk'.split()
tok = Tokenizer(models.WordLevel({w: i for i, w in enumerate(dict.fromkeys(words))}, unk_token='<unk>'))
tok.pre_tokenizer = pre_tokenizers.Whitespace()
tokenizer = PreTrainedTokenizerFast(tokenizer_object=tok, pad_token='<pad>', unk_token='<unk>', eos_token='</s>')
te = UMT5EncoderModel(UMT5Config(vocab_size=64, d_model=32, d_kv=8, d_ff=32, num_layers=1, num_heads=4))
tr = WanTransformer3DModel(patch_size=(1, 2, 2), num_attention_heads=2, attention_head_dim=12, in_channels=48, out_channels=48,
                           text_dim=32, freq_dim=256, ffn_dim=32, num_layers=2, cross_attn_norm=True,
                           qk_norm='rms_norm_across_heads', rope_max_seq_len=32)
vae = AutoencoderKLWan(base_dim=16, z_dim=48, dim_mult=[1, 1, 1, 1], num_res_blocks=1, temperal_downsample=[False, True, True],
                       latents_mean=[0.0] * 48, latents_std=[1.0] * 48, is_residual=True, in_channels=12, out_channels=12,
                       patch_size=2, scale_factor_temporal=4, scale_factor_spatial=16)
sch = UniPCMultistepScheduler(prediction_type='flow_prediction', use_flow_sigmas=True, flow_shift=5.0)
pipe = WanImageToVideoPipeline(tokenizer=tokenizer, text_encoder=te, vae=vae, scheduler=sch, transformer=tr, expand_timesteps=True)
pipe.save_pretrained(out)
print('TINY WAN saved to', out)
