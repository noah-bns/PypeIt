==========
GTC OSIRIS
==========


Overview
========

This file summarizes several instrument-specific
settings that are related to the GTC/OSIRIS spectrograph.

Common Items
============

Targets centered on chip 2
++++++++++++++++++++++++++

GTC/OSIRIS has two detectors with the object of interest always centered on
chip 2.  For many users this might meaning executing :ref:`run-pypeit` with the
``-d 2`` option, or by setting:

.. code-block:: ini

    [rdx]
        spectrograph = gtc_osiris
        detnum = 2

in your :ref:`pypeit_file`.


Standards taken with wide-slit
++++++++++++++++++++++++++++++

GTC/OSIRIS standards are not taken with the same setup as the science.
The standards are taken with a 2.5" wide slit, so standards are exempted
from the usual criteria for distinguishing unique setups and are simply
included in the setup(s) with the same dispersion element.

MOS fails
+++++++++

MOS setups are prone to failures, particularly when slits are very close
together (which can lead to overlaps that are identified as slits) or very
short.  For overlapping slitlets, one can set:

.. code-block:: ini

    [calibrations]
        [[slitedges]]
            minimum_slit_length = 2.

to avoid these overlapping regions from being identified as slits.

Similarly, short slits which cause problems for flat-fielding,
sky-subtraction or object detection can be ignored by setting the same
parameter to ~4.0

.. TODO: May want to test this again once the new overlap parameter in the
.. EdgeTracePar is available.


.. VERSION HISTORY
   --------------------------------
   v3.0 + Noah Bensoussan, 16/11/2026
   - NEW: Document opt-in BADSKYSUB extraction, no-sky behavior, and flexure.

Extracting slits flagged ``BADSKYSUB`` without sky subtraction
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++

The ``extract_badskysub`` option permits boxcar extraction of slits flagged
``BADSKYSUB``. It is an opt-in option and defaults to ``False``. It only
changes behavior for ``gtc_osiris_plus``; setting it for another spectrograph
has no effect.

Add the following to the ``[reduce]`` section of a GTC/OSIRIS PypeIt file::

    [reduce]
        [[extraction]]
            extract_badskysub = True

When enabled, only the ``BADSKYSUB`` exclusion is relaxed. Other slit flags
that exclude a slit from extraction are still honored, and the original slit
flag remains in the output. A flagged slit with an object is extracted by
boxcar directly from the processed science image. Neither global nor local
sky is subtracted, so sky emission and residual background remain in its
spectrum; this is not a substitute for a successful sky subtraction.

Spectral-flexure measurements deliberately continue to exclude
``BADSKYSUB``-flagged slits: no global sky-line or local object-based
spectral-flexure correction is measured for those slits. Consequently, their
wavelengths can retain a slit-specific offset. This option does not disable
spatial-flexure correction or the configured wavelength reference-frame
correction, which are separate steps.

