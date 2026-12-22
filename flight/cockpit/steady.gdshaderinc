// Far from the origin positions come in steps: 2 mm at SFO, 25 km out. Adding the
// aircraft's place to every part and taking the camera's away again leaves an error of
// that size, another one in each part and each frame, so the panel shakes and close
// surfaces flicker. Parts of the cockpit know where the eye is in their own space and
// skip the detour. steady.gd sets it; without it nothing changes.
instance uniform vec4 pilot_eye; // w is 1 when set.
#define HOLD_STEADY if (pilot_eye.w > 0.5) { MODELVIEW_MATRIX[3].xyz = -(mat3(MODELVIEW_MATRIX) * pilot_eye.xyz); }
