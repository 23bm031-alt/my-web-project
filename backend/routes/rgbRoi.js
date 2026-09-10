const express = require('express');
const router = express.Router();
const { createClient } = require('@supabase/supabase-js');

// Initialize Supabase Client (sanitized against stray newlines/pasted text)
const supabaseUrl = (process.env.SUPABASE_URL || '').split(/[\r\n]/)[0].trim();
const rawKey = process.env.SUPABASE_SERVICE_KEY || process.env.SUPABASE_KEY || process.env.SUPABASE_ANON_KEY || '';
const supabaseKey = rawKey.split(/[\r\n]/)[0].trim();

if (!supabaseUrl || !supabaseKey) {
  console.error('[RGB ROI] WARNING: Supabase URL or Key not set in environment.');
}

const supabase = createClient(supabaseUrl, supabaseKey);

// POST /api/rgb/upload - Upload a new image/session and its ROIs
router.post('/upload', async (req, res) => {
  const { image_name, rois } = req.body;
  if (!image_name || !Array.isArray(rois)) {
    return res.status(400).json({ error: 'image_name and rois (array) are required' });
  }

  try {
    // 1. Insert into rgb_images
    const { data: imgData, error: imgError } = await supabase
      .from('rgb_images')
      .insert([{ image_name }])
      .select()
      .single();

    if (imgError) {
      console.error('[RGB ROI] Error inserting image metadata:', imgError);
      return res.status(500).json({ error: 'Failed to save image session', details: imgError });
    }

    const imageId = imgData.image_id;

    // 2. Prepare ROI rows referencing the imageId
    const roiRows = rois.map(roi => ({
      image_id: imageId,
      roi_id: roi.roi_id,
      roi_label: roi.roi_label || `ROI${roi.roi_id}`,
      average_red: roi.average_red,
      average_green: roi.average_green,
      average_blue: roi.average_blue,
      roi_x: roi.roi_x ?? null,
      roi_y: roi.roi_y ?? null,
      width: roi.width ?? null,
      height: roi.height ?? null
    }));

    // 3. Batch insert into rgb_roi_data
    const { error: roiError } = await supabase
      .from('rgb_roi_data')
      .insert(roiRows);

    if (roiError) {
      console.error('[RGB ROI] Error inserting ROI data:', roiError);
      // Clean up the image record to maintain consistency if ROI insertion fails
      await supabase.from('rgb_images').delete().eq('image_id', imageId);
      return res.status(500).json({ error: 'Failed to save ROI data', details: roiError });
    }

    return res.json({ message: 'Uploaded', image_id: imageId, roi_count: rois.length });
  } catch (err) {
    console.error('[RGB ROI] Unhandled error during upload:', err);
    return res.status(500).json({ error: 'Internal server error', details: err.message });
  }
});

// GET /api/rgb/images - Get list of images/sessions
router.get('/images', async (req, res) => {
  try {
    const { data, error } = await supabase
      .from('rgb_images')
      .select('*')
      .order('created_at', { ascending: false });

    if (error) {
      console.error('[RGB ROI] Error fetching images:', error);
      return res.status(500).json({ error: 'Failed to fetch images', details: error });
    }

    return res.json({ data });
  } catch (err) {
    console.error('[RGB ROI] Unhandled error during images fetch:', err);
    return res.status(500).json({ error: 'Internal server error', details: err.message });
  }
});

// GET /api/rgb/images/:imageId/rois - Fetch ROIs for a specific image
router.get('/images/:imageId/rois', async (req, res) => {
  const { imageId } = req.params;
  try {
    const { data, error } = await supabase
      .from('rgb_roi_data')
      .select('*')
      .eq('image_id', imageId)
      .order('roi_id', { ascending: true });

    if (error) {
      console.error('[RGB ROI] Error fetching ROIs:', error);
      return res.status(500).json({ error: 'Failed to fetch ROIs', details: error });
    }

    return res.json({ data });
  } catch (err) {
    console.error('[RGB ROI] Unhandled error during ROIs fetch:', err);
    return res.status(500).json({ error: 'Internal server error', details: err.message });
  }
});

module.exports = router;
