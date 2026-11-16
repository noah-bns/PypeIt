# VERSION HISTORY
# --------------------------------
# v3.0 + Noah Bensoussan, 16/11/2026
# - NEW: Test OSIRIS Plus gating, slit-mask preservation, zero-sky boxcar
#   inputs, and bypass of local sky subtraction for BADSKYSUB slits.

from types import SimpleNamespace

import numpy as np
import pytest

import pypeit.extraction as extraction
from pypeit.extraction import (
    MultiSlitExtract, _extract_badskysub_enabled, _slit_extraction_masks)
from pypeit.slittrace import SlitTraceBitMask


def test_badskysub_option_is_limited_to_gtc_osiris_plus():
    par = {'reduce': {'extraction': {'extract_badskysub': True}}}

    assert _extract_badskysub_enabled(
        SimpleNamespace(name='gtc_osiris_plus'), par)
    assert not _extract_badskysub_enabled(
        SimpleNamespace(name='another_spectrograph'), par)


def test_badskysub_slit_is_extractable_but_not_flexure_eligible():
    bitmask = SlitTraceBitMask()
    mask = np.zeros(3, dtype=np.int64)
    mask[0] = bitmask.turn_on(mask[0], 'BADSKYSUB')
    mask[1] = bitmask.turn_on(mask[1], ['BADSKYSUB', 'BADWVCALIB'])
    mask[2] = bitmask.turn_on(mask[2], 'SKIPFLATCALIB')
    original_mask = mask.copy()

    badskysub, extract_bpm, flexure_bpm = _slit_extraction_masks(
        SimpleNamespace(mask=mask, bitmask=bitmask), allow_badskysub=True)

    assert badskysub.tolist() == [True, True, False]
    assert extract_bpm.tolist() == [False, True, False]
    assert flexure_bpm.tolist() == [True, True, False]
    assert np.array_equal(mask, original_mask)


def test_badskysub_extraction_disabled_preserves_slit_mask_behavior():
    bitmask = SlitTraceBitMask()
    mask = np.zeros(1, dtype=np.int64)
    mask[0] = bitmask.turn_on(mask[0], 'BADSKYSUB')

    _, extract_bpm, flexure_bpm = _slit_extraction_masks(
        SimpleNamespace(mask=mask, bitmask=bitmask), allow_badskysub=False)

    assert extract_bpm.tolist() == [True]
    assert flexure_bpm.tolist() == [True]


def test_badskysub_boxcar_uses_unsubtracted_image_and_zero_sky():
    image = np.arange(12.0).reshape(3, 4)
    ivar = np.ones_like(image)
    zero_sky = np.zeros_like(image)

    class SpecObj:
        def extract_boxcar(self, *args, **kwargs):
            self.args = args
            self.kwargs = kwargs

    extractor = SimpleNamespace(
        sciImg=SimpleNamespace(
            image=image,
            ivar=ivar,
            base_var=None,
            img_scale=None,
            noise_floor=None),
        waveimg=np.ones_like(image),
        fwhmimg=None,
        flatimg=None)
    sobj = SpecObj()

    MultiSlitExtract._extract_badskysub_boxcar(
        extractor, sobj, np.ones_like(image, dtype=bool), zero_sky)

    assert sobj.args[0] is image
    assert sobj.args[1] is ivar
    assert sobj.args[4] is zero_sky
    assert np.all(sobj.args[4] == 0.0)


def test_local_extract_bypasses_local_sky_for_badskysub_slit(monkeypatch):
    image = np.arange(12.0).reshape(3, 4)
    ivar = np.ones_like(image)
    slit_id = 101

    class SpecObj:
        SLITID = slit_id

        def extract_boxcar(self, *args, **kwargs):
            self.args = args
            self.kwargs = kwargs

    class SpecObjs(list):
        @property
        def SLITID(self):
            return np.array([sobj.SLITID for sobj in self])

        def copy(self):
            return SpecObjs(self)

        def __getitem__(self, item):
            if isinstance(item, np.ndarray):
                return SpecObjs([sobj for sobj, keep in zip(self, item) if keep])
            return super().__getitem__(item)

    class Mask:
        def copy(self):
            return Mask()

        def turn_on(self, flag, select=None):
            assert flag == 'EXTRACT'

    def unexpected_local_sky(*args, **kwargs):
        pytest.fail('Local sky subtraction must not run for a BADSKYSUB slit')

    monkeypatch.setattr(extraction.skysub, 'local_skysub_extract', unexpected_local_sky)
    sobj = SpecObj()
    sobjs = SpecObjs([sobj])
    slitmask = np.full(image.shape, slit_id)
    science_image = SimpleNamespace(
        image=image,
        ivar=ivar,
        fullmask=Mask(),
        base_var=None,
        img_scale=None,
        noise_floor=None,
        select_flag=lambda invert=False: np.ones_like(image, dtype=bool))
    extractor = SimpleNamespace(
        global_sky=None,
        sciImg=science_image,
        slits=SimpleNamespace(spat_id=np.array([slit_id])),
        extract_bpm=np.array([False]),
        extract_badskysub=True,
        badskysub_slits=np.array([True]),
        bkg_redux_skymodel=None,
        slitmask=slitmask,
        sobjs=None,
        objmodel=None,
        skymodel=None,
        ivarmodel=None,
        outmask=None,
        extractmask=None,
        steps=[],
        waveimg=np.ones_like(image),
        fwhmimg=None,
        flatimg=None,
        show=lambda *args, **kwargs: None)
    extractor._extract_badskysub_boxcar = \
        MultiSlitExtract._extract_badskysub_boxcar.__get__(extractor, MultiSlitExtract)

    result = MultiSlitExtract.local_skysub_extract(
        extractor, np.full_like(image, 5.0), sobjs, show=False)

    assert sobj.args[0] is image
    assert np.all(sobj.args[4] == 0.0)
    assert np.all(result[0] == 0.0)
