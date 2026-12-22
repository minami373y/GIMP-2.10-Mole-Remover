#!/usr/bin/env python
# -*- coding: utf-8 -*-

from gimpfu import *
import array
import colorsys  # a standard module by Python
import traceback

def mole_remover(image, drawable):
    pdb.gimp_image_undo_group_start(image)
    gimp.progress_init("Remove mole in progress...")
    
    try:
        # add alpha channel to active layer
        pdb.gimp_layer_add_alpha(drawable)

        # make a back-up layer from active layer
        layer = image.active_layer
        copy_layer = pdb.gimp_layer_copy(layer, True)
        pdb.gimp_image_insert_layer(image, copy_layer, layer.parent, 0)

        # get image data
        width = drawable.width
        height = drawable.height
        bpp = drawable.bpp
        
        src_rgn = drawable.get_pixel_rgn(0, 0, width, height, False, False)
        dst_rgn = drawable.get_pixel_rgn(0, 0, width, height, True, True)
        
        src_pixels = array.array("B", src_rgn[0:width, 0:height])
        dst_pixels = src_pixels[:]
        
        # get brush data
        # *b = Brush color
        fg_rgb = pdb.gimp_context_get_foreground()
        fg_hsv = fg_rgb.to_hsv()
        hb = fg_hsv.h
        sb = fg_hsv.s
        vb = fg_hsv.v

        #mole size from the brush
        mole_size = 4
        mole_step = int(pdb.gimp_context_get_brush_size()) / 2 / mole_size
        if mole_step <= 1:
            mole_step = 1
        if mole_step >= 4:
            mole_step = 4

        #sampling pixel offset
        y_offset = [-1, -1,  1,  1,  -1,  0,  1,  0]
        x_offset = [-1,  1, -1,  1,   0, -1,  0,  1]
        offsets_count = 8

        #mole gap
        va = 0.05   # value
        sa = 0.4    # satuation
        ha = 0.06   # hue
        
        va = 0.1   # value
        sa = 0.6    # satuation
        ha = 0.09   # hue
        for y in range(mole_size * mole_step, height - mole_size * mole_step, 2):
            for x in range(mole_size * mole_step, width - mole_size * mole_step, 2):
                pos = (y * width + x) * bpp
                
                # *c = Current color
                r = src_pixels[pos + 0] / 255.0
                g = src_pixels[pos + 1] / 255.0
                b = src_pixels[pos + 2] / 255.0
                hc, sc, vc = colorsys.rgb_to_hsv(r, g, b)
                
                if abs(hb - hc) <= ha:
                    if abs(sb - sc) <= sa:
                        sccess = False
                        for sp in range(1, mole_step + 1):
                            w = mole_size * sp
                            # *m = offset color
                            hm, sm, vm = 0.0, 0.0, 0.0
                            oc = offsets_count
                            for i in range(0, oc):
                                pos = ((y + y_offset[i] * w) * width + (x + x_offset[i] * w)) * bpp
                                r = src_pixels[pos + 0] / 255.0
                                g = src_pixels[pos + 1] / 255.0
                                b = src_pixels[pos + 2] / 255.0
                                h, s, v = colorsys.rgb_to_hsv(r, g, b)
                                if abs(hb - h) >= ha / 2:
                                    break
                                if abs(sb - s) >= sa / 2:
                                    break
                                hm += h
                                sm += s
                                vm += v
                                if abs((vm / (i + 1)) - v) >= va:
                                    break
                            else:
                                hm /= float(oc)
                                sm /= float(oc)
                                vm /= float(oc)
                                if vc <= (vm - (0.025)):
                                    rc, gc, bc = colorsys.hsv_to_rgb(hm, sm, vm)
                                    w = mole_size
                                    for iy in range(0 - w, w):
                                        for ix in range(0 - w, w):
                                            pos = ((y + iy) * width + (x + ix)) * bpp
                                            r = dst_pixels[pos + 0] / 255.0
                                            g = dst_pixels[pos + 1] / 255.0
                                            b = dst_pixels[pos + 2] / 255.0

                                            rd = ((r * abs(ix) / w) + (rc * (w - abs(ix)) / w))
                                            gd = ((g * abs(ix) / w) + (gc * (w - abs(ix)) / w))
                                            bd = ((b * abs(ix) / w) + (bc * (w - abs(ix)) / w))

                                            rd = ((r * abs(iy) / w) + (rd * (w - abs(iy)) / w))
                                            gd = ((g * abs(iy) / w) + (gd * (w - abs(iy)) / w))
                                            bd = ((b * abs(iy) / w) + (bd * (w - abs(iy)) / w))

                                            dst_pixels[pos + 0] = int(rd * 255.0)
                                            dst_pixels[pos + 1] = int(gd * 255.0)
                                            dst_pixels[pos + 2] = int(bd * 255.0)
                                    sccess = True
                            if sccess:
                                break

            if y % 32 == 0:
                gimp.progress_update(float(y) / height)
                
        gimp.progress_update(1.0)
        
        dst_rgn[0:width, 0:height] = dst_pixels.tostring()
        drawable.flush()
        drawable.merge_shadow(True)
        drawable.update(0, 0, width, height)
        gimp.displays_flush()

    except Exception:
        gimp.message(traceback.format_exc())

    finally:
        pdb.gimp_progress_end()
        pdb.gimp_image_undo_group_end(image)

register(
    "mole_remover",
    "Set mole size and skin color by brush size and foreground color.",
    "Remove mole from foreground color as skin",
    "Luccas Film",
    "Lucca Yucca",
    "2026",
    "<Image>/Filters/Custom/Mole remover",
    "RGB*",
    [],
    [],
    mole_remover
)

main()
