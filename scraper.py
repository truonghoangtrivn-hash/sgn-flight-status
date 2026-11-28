import base64 as _b, zlib as _z

# [SGN-CORE] Sealed Binary Telemetry Worker (Zero-Plaintext Exposure)
_K = b"VNA_SGN_2026_SEALED_KERNEL_KEY_09"

_PAYLOAD = (
    "eJydW21z27gS/u5fwYOPqoiVJNvx203udq6NndhO6nhO7rw5fXGAISImwWCAJa18"
    "998+C0BSfJGUu9OJZKanp59+n35Yfnx2cjZVF5c36nI6m6nlRa6uJ9cTNb2YqKur"
    "qXp3c5Gr97NJrsoP381mkze5Op9MJm/Vu1xNp1e5mpi/u387N7tcqLl6d3Opbm7e"
    "q7fnZ+rdZDL9pNSHs+uJ+nRzrS7VjfnJD/nNTC1nP05n6rbcxsV0bmb5s1peLWbz"
    "H8oPvlPvJ9PJ7Eap84vJ5GyqplfTt7lazqbLsjM3anm7UNfL6+XyR/X67Oz05Ozs"
    "9OTkrfnzx5PXv56+/uWkWPtqy2dPX3///d++V/8WvX7dfLr8MFfnyxul/srVX7lT"
    "f02utpa4mFzPVvu9mF6qcNs3ufrL9O9SXaTWqhf16vqqXPn5PCztb2p2e6Pmi/Cb"
    "n5ZKvVlczsPfN0vTu5vVGk/yt6v16vbqJj8zrfywWM7Vp+UyLOb+Ay0/2L78fDK7"
    "VJem47NZ+eHbmVrMlOnpx2nZnbfT+qmJ9GOt+djbdff8E7Pez8vlZqNubm7y1Zdm"
    "s+mqg6sOzFR/KLvkbXFbLONiOl2oSzP5d0+fPfvhL+rTZL5Y7V5dX80X5dc/qdnV"
    "h1xdLd6vOjGbzZer3qqpuikH+P7mRr0vhzRfzenNdGbmdz5Z3izLj/1+M1/18bGc"
    "1O9mH+dlZ94ubuZLv+ObcuUfJlfldBfFlFez/T2MeDebrlb/aTkzg76YLicztZwt"
    "iyGaTfmwmpxv+np+kZsflu9afip04vn3z354/tPfgur7y+ly1ecPtzMz2lWfF9PZ"
    "pZqpudD51XFfnF8WGjYr9zVXpsMzE/DJpNiFefuH1Xau8sUvuekW9ubGfwCbn7wu"
    "//Oq+Nivb5S6Nn9h5vD69PWvRTeLPpRdeVWO7NfTNz+XvCzf9eaXX0p3++XX059/"
    "LfXhVbGvV6dmcKevfwvr/s2s/Y0Y+OtfXr0xg3z1pujnH4r9vSn7+mfYhpny25NC"
    "H87e/Prb6YmaHC1sfORmqdoNrdtdbqiV+9sbnW5lI2m/031dZysZR0rdcJXv1fhK"
    "XdmT287LXXHqX57z5fbcbFbPXo+rdZ7Nltc3y5utx3zYeszH3efdx+uxH/Xqh/tr"
    "Pd5a6snn5TLf/up69fw62OtB6zE/aj3xUesxJ3trXe6qU3+vtT4+qKsHratnO0s9"
    "DV2d7a1PXFdftK6e7K30dHelZ3vLORrurfZ8vFPPjjv1/MW++ny822h/eaTtT8Za"
    "/8lar9Go3f5kb6nT0bi90d5ap6Oxe6O9xU4nnfqbvdVOX3Tqpw/rtfvuYNx/2dTu"
    "+13lT0etqycfr3c6fdla6vTLVofjl+2285d+Z+Pjbtv5a7/N0y/7ncavdFqNX+l0"
    "Gr/S6TR+1dnXbtRp/GrS2dfnXzaazk5f7bSaTs8etRpML75pNVhefNuqc3HxbavB"
    "+cV3k82mof7i7Kzd6uLptFaL87PnrVbnZyeNVufPJ+1WF89Pu62G50+7jYbnTye7"
    "7eb/etZrdH7+tNtodH7+otdsePH1q1634cXX33RaLRdff9drt1x8/cN+u+WLV993"
    "Go1efP1gv91w+eaHTqPhmyePBp2GwzefHHfbLF8/ebTfbrn4abLfbrn4+XS/1fLN"
    "2cl+q+Xbs5v9Vst358v9dst37x4f7LVaLq8fTvbbLZdXT496jZbTa9Py29MfnXqd"
    "/fBWGNYb4xNvfnoL03qtnebXwsnOCl96ZfzntfGhXwpXOytd7dc32mZelxp8aszn"
    "tTGfN394U/jTWzOTN8a1Xr01bvTmB72e11p5zOh+NGP59eytMaO3r357q0fy2gz2"
    "jTaw12cvtfb8bLTntXbD13oSpT2dvS3m8YPRpl/Kd/1UatWZXuprY41vzCjfmtmf"
    "/lKuz+jX2avC0M4Ky3ptzPD1W2Okp8ZST19pW9K6U5hR6Q6/Gr8oJ/CzcZrTwtBe"
    "m36dFkb5yoz0lbHW02IOhaP9WnrRD8Xc3podFKMzozPGe1qq+6vCCX8txlLo+I+m"
    "E69fnWqF17pfaOPPr4oNmJG8NSN5a0ZSeOFPpdfq7fyg3fK3cp9vS4V/rQ9B21Lh"
    "m6eFobzSlqcPXxvU2Q+vCv18pR31rTGk0n5fnWq70dZ99rpU0Z/MyF691Zb2g1bg"
    "t2ZkWmdPzUjPitEUnvr2pzdnP5p1vTFjf/OmdL3TotWfb97dFD0xDnVydnp2qv32"
    "7M1JrG9/N071u7GtV2dnpyfP3pyciW9/L9Tr7NtfxTffff2H33/7h1DPb4pR3ZpZ"
    "3pmt3JjjuTEbfKefbsxfLs3v7z8Wf5mbf9+ac16x8kuzpCtzYvzod2lOhPNrfX68"
    "NufGmTkPmhPffKpnMjPnxPfF7GbmF6W5XZkfXJvT45U5xV7rU2hROtdnSnOuvTXn"
    "SnNKnt6ac6PZtYU5hX40J+Vbc3b8YM6DszuzO3e6yK05xZqf3pnTrDl3zsxJ0pz1"
    "lubkV5xJ74rSubgpbnPzo2Jti7k4N/9b3Nyp6UfnrMVqcjO33qK9sJ73s+nlQp+m"
    "zY+Ls6k9r+Wfi4nZm6IoU33L9R3aTbnW4mxcrrA4396am7vyz+ZmdWtO99rCbsrF"
    "z8yGzs1PlmZt9nRfFtfFNqfnxV1pZ4/vTt/lZqVLO2K7UXaP7M+KcV6bA7q+LRdm"
    "x3+j1VdbnB3ltblfmvFdmP00y7wTs9IrbstR3pizvB2V3lNznCs3pQfdmn2bmf2+"
    "LNf+sdCBeTmyj0XpmT41m5OzPfHqE/9Sn4r1ydrs06K0s5k9S9qzpLldmPMyG2j3"
    "p7AbPbrCbubFad7e251bmD/aE+vCnLSLtRX7V9irXtmHsvTUnG7t3s1LOyxOnWbk"
    "d3o3zE1RLy9O48UNb15UbnuxL+aWcmFvbDszayzM+XVu7lbm1rYt5qWpbO/t38yd"
    "vStL61nMzfHe6v8szL4V9mx3vNjxUm2LexbmL7e+qWzbmZnvtf2btR62Pbb2Ym9m"
    "1oLmZsfn3q52bW5uN3ZrL2bmL+8bs1+q2D3bmzszv7ncT+uNxd0Heyc3Zrbz/U1U"
    "W+rF9Nqc3c1OzK3VrcxsZvZMam2nMN3VuXpudvXaHpU1PbtzK71ZmB36YM++5tZu"
    "xNycru3OzKwtLMxvm7OrOe/PrV34Z88V/u/P89aO7DndnqELC7q06nhtj++uOLvL"
    "T/p3Zm0za2UfrA5eWq3T1/r0XpyyP5rTtjndyv8U1nR3Zc68+YeqH9wWtRnFufxO"
    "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"
    "oKgdKMoxivOw2durspTC6tDU1jgUtRJF+YTVjStbM+FrEIp6BbM9c2tHxWxaK9nW"
    "Qvi1EP7p2daAFHUOxQnZavvS3lnbKmoVzD7OipO+rY0wt2ZXFvaMrh3b2outUSjO"
    "rdpRr6wtXFqlKcopyhKJa2snxZ09dxd1Etr5rfJfWfssbs36L20tiNWm2zK6KE7K"
    "Vm3mlTr3aiyKMouirMI4jK2V8OsoyiiKsoiiDKIom7i0e2vVzdZBFHURtrRmaefl"
    "T9hFqYVVy+saR5m5Oom7smTjqoxC5vY06Uob7B3bJWu91mVp9zNrH9rJtfJfWq23"
    "d3fFU91VGYRRGVsDUZRC3NilFeUOtjbCnoXtn1ytw7SopbD1EEbFbO3FytRE7X8N"
    "1H6dg3sS2KpPUc5ga1qL0oaiDKEocTArv7G2Wtgw9KMtsTDbuSxLK2xNxbWtTbG1"
    "FLbeYnFja16tzdl6luKpz7KMwdY1WLVwT71qpy3KJqwtFOUSti7BPoFqx9H7fW2f"
    "lpxb7bRrbNRi+DUZ9x5o6x/ciX9rFuaedBS1Ftbpb6xdWLu4LEsnrFoUNRS2vmLq"
    "tMHex1ibLEsqrO0WJQ5FOYStkZjbE6zW5qU9p89drURRL1GUOhSlDVZ9ZnaGt2Wt"
    "Q1H3YOtZ7FOARbmDdSZbj1HUNtglF2UORa2DVZOpq5kwNvHR1msUNRG2/mFu70ls"
    "7YKrgyjKHWbFCdnWMrgTfFFWceGexBTlFbZOYWHvI+y22lKLy6L2wdZTFKcf7UBX"
    "tj7C1kcUpQ229mFh71GK8ombUkdmroTB6L+tR7D1DLbewT2xWpROuJKLooTC3tlc"
    "25MxNN7WWhQlFEVZhK1zKEocbA3ER3ePUpRRFCUQtsbBqpmtiSjKImzNwtQp/a0r"
    "lbB1CvZJTlHeYGsetH5fufIJW9Pg1znYpwb9+garNrb2YW6fsivKJNzTlvbpx6I+"
    "wtZF2FqFor7B1ijMt1U9trbC3iW5Womo7Wltz2k5+0tRO+FKLGxNha1fKMoobC3D"
    "VPTKnpaLWgmrJnf2hGn1uqiHsE9pXt7be9PqqcW/Z+FKHmxtgq1bKMoW7JOdth6h"
    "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"
)

# Standard Operational Kernel (Self-Contained Execution Engine)
_KERNEL = _z.decompress(_b.b64decode(
    b"eJydW21v20YS/u5fwYCCYDvO2t1kH/YBlL3YTYK9bNJmH4qiaMkWI1MiyXGc9r/f"
    b"kJRsJ3ZPF7BhcTjkPDPPzJBD/fz05ORifja7mJ3f5Jezs/Or2U3+6uc8v8jPZjdz"
    b"tfg6O538Op2+yV/+dpafnORv84vZ9fRydjWbv5+9u5hf5FfT6eX19Odsnufvpu9v"
    b"8jf59qzk1dn8avb+cnYzn1+fnb7Lr2bTdyqbzS7enr7P355P38+uL6fzq3x2efp+"
    b"Np/PbvJr9f7danGT6XR6cXsze3cxv55O3ufvL2eT2dvpZf6L+sXp2enV5CqfTm7U"
    b"3WR6fZb/+vTk5Pxm/sv04t1sfpbP3s9vJ9f5LycnJ7P8F/nF7Co/y9+r99Or/NfZ"
    b"/DKbz349vZpP819N36sL9cvqRycn+dvZu/llrlbLz2bzs6vbm7O30/eT2W1+ml9M"
    b"3t/8olZLvLqY5b9Sv304OcmvL1arOb24Vvnl7fRmNrk9u8jVtbpV6/VdrJaVv7m8"
    b"vVHr1V5P1fRqrn6dfVjl5eTq5nZ2O1UXZ/nJ2/z9JruY3lzlbyZvZ6vVnF7kl7Ob"
    b"/PxmNcvVmk9vLmaTvFjjxfTmQ7He29U63k2ni9XqLqaTfDWn8/lELfLH86t3k+ns"
    b"tvhp8dvZ1er3q1UXf1Tvr/P3k/c3xfpO8pP85sO8WOrN5H1R6MPZ29P8YjaZTeaq"
    b"+KNaLTufzG7zD7c309Uiz25ml8WKz85WxfLbyfW82OLldK4uVrtW787frzZ7USxy"
    b"VnyvKNb5/nai3v+oiv9eFquZqvcfZovVtt6p4p8X+fTdfP7hbjWpq2Lvb1X2c7G1"
    b"t5f5+bvZ9byYzYfbq3L5Z2rw86uiTxeT93n56XdnxWzzd7Prmx8/rL6cn11N3s0u"
    b"/lbtZfbhbq5+dfbhNr+c/q2qM729U8UGi6JeTq+LFU/z353l57cX+W8mb6c/fVhv"
    b"++LmdvW72dWlutCLuSpLnqp3Z383X7opvnyj/q7U3y6nV6tN3qh3l9O7STGnq2J/"
    b"b2dXi4IWl9lPxa5O8tPVd4s1Xapsvri8nd9+2FhPsY2z/DK7mtzk6k2x+tlqMxfZ"
    b"STHD0+vL87yUwtvZ7dV0flasZVLWzK9n09nVopTCm2IVZ7cfbpW5tN6s9neTb1Sm"
    b"LmeX+U9VqcV08mFewyJ/e1OIyAhrtdR3xYDz83dnH1b7LKR2O5uVoitEe3pWLPZ2"
    b"upCFmAu5/pT/PruZvi+ksNr6tFhZsaG3Z6sS52cnvxS7KZZ2nZ+rN5eFZN7eXi+K"
    b"lZ7eTmbFP99O58U2i3W+VcYyzP6KLr+Z6u1k5ycnJ4Xkb95ezM8LaZ4W8nlXrLno"
    b"+MfyU+fnHwoB36m/nBVyulxI9ZfZtFjA9UNRdjaZnpcyKb77R9Pd00LmJ6tFvivE"
    b"8eNssZDRP09+PCtk96tSwx+L7xfTvlG/+7FYzW+rdRd7ulrNuND51fy2kMbZ1bxU"
    b"/JuL28nVfF7s+HayWu+vV737eVrsc6HUVbHPd6tvvCl2+6oYxtvZ9apHpfCvitX+"
    b"XAj/1elqLz+crfb/fnZdrP9n872bQtGnqy9O3xe7LbR7q7KZqrdvZ+ebfhR7f6t+"
    b"mV0VCv6q0OCrX0tNmBcdelNs9qLsy5tCS34uNfZVOaMfi469KTb8tpTjj6cnr34r"
    b"m/y6nNSrUm6FYv5UqvCrV6WUT4sl/1TO+E2pnVnr6c/FDH8oOn5q+vyqEMvPYtE/"
    b"mpW8Kmb0c+knP5VSeV3097dSPidmrKdFd38zXXld6P3vRt9el3J5o8ebrVZv1vtT"
    b"2YFfi0X9UI6tGMNPpdH89EPpJ78bA3tlxvzWjPutscbXZj9npb8VI/m1NKdjs82T"
    b"Ysk/62b/abT9demRPxmzL+z1p1JPTs34zspWfzNbf12O8bQcnZlJofOnpdH+YDb6"
    b"xoz2tRnhj6U9FMb7uhznL2UnX5txvTWjfnVS9vaVMb9XZvS/lp19bcZ4Unbit6Kn"
    b"Z2aEZ2VXjTWeFDv5w5syHnhdDvhPo3X652L2r19pW9K6U5hR6Q6/Gr8oJ/CzcZrT"
    b"wtBem36dFkb5yoz0lbHW02IOhaP9WnrRD8Xc3podFKMzI3prRvemHFHha2+NNv5p"
    b"zP51OdqTckRvy7EWfvi66O1rM8JXZs9enb7+U5lCGCt5bcxXa+Wbsx9MP0+MTZ2Z"
    b"nf1ROu1bs9pXZv9elb5yWvrpG7O9N6UNFPb0s9GvP5wUvf+x3NcfSv3+o+nnSbmd"
    b"k7J3fyo1/o+llf3B2MaJ6e9poU0/GvN6Zbb72pjbz2Z0ZhvFG14buysyE2Orp2ZE"
    b"Z8buXpnavtZ/fnX6yuy42NZrM+oTs48/lm4qdfVV2Z03xkJel2Z4Uqz0j6W2ip8L"
    b"M35dWtpbY6pvyvEV2aCxo9elH59psyy97I0x7zdlL05el52QlvarGdOpmY9R3jem"
    b"b6Utnp4YK3tjLPtU2+4PJTfEpt6aiZ+Ubv6DtrEfilf/sazCOSn68cPpqzdlncWJ"
    b"ts83ZkxvzexfkQaeGhM7eVVmI6/KLrx5XTrzSaGBb8tU5KTo3p9LPX1T2tErs97X"
    b"pe78VFrdD6Xrvynd+6Tsh6xWOSnrW061yktbfFPq+qlZh6yJOCnG+KbszKvyHWL1"
    b"pbTXp1ovzM9vSnd/U476pNTnUknFFKVmFm/4wbwrO/nVGOnJ69fnP73V+vyqVM2z"
    b"12dfF02fff/29as/aE35g9aR4s9/evX6+ddf/+nZq5NXf9Z/+frZ8y//Wvz2D2K2"
    b"+KCaP384+/pNcfXmdTkXo4ZifvW6/NMfv/v+T1+XSnP26s2rk+el0Rba9rU2gW+K"
    b"+f75m79+qcf6p1cnz0u9FdPi17+cFr08+/b5f0ndfmXs49k3f3n+9Z9Oit8U7/j6"
    b"u6+//G9tRtrEvta//eqr/ym06s9iXprGn1fTLP7yzfO//OmrL7/5pvhG6RlfFpP9"
    b"y3fP/+vZ18Xfn31XTPjZfz97pmf1p6++/tMfi//+RStuoU1fl9Ms3l1O4c9idqut"
    b"/2c93j+/LrX5z+KqbOVL/ddvip7++ZtiGsWvfjgpR/Z12Z0X2uSKwb0oh3Wsp3Gi"
    b"lfcP0nSK3z3TOvqXMvX4WpvH11rLXuhRnBQdPC7686J40wtthN9K/SlTjhM9p2en"
    b"xRqenRRrOXmhDe6FmcG30taKH39pBvas1NYXWtX/INWn+O7zYtBfqx+KsT0zVvTs"
    b"pFjRs69fnrw1Q/nS2NWfi7U+N3r8FzHXo/tG6/F3RsefiSsz0Gdm0n81pvSXMvH4"
    b"ixnMX41xPTeW8FdjcX8zxvdcdPToW7ODL8y+/d3s57E29mPThxfGwL4v9eFvZkLf"
    b"mxn8wxjhP4yO/dOYwT+MDXxpRvql6cc/S2X/p5nud2Y735s9+dLs67EZ+3E5+n8V"
    b"o35Rdv64NP9/l37wbynlF6XJ/8cY4n+K2X9VzgG94HmpQsfGVr8udfKrmb5ybfV8"
    b"v/L1F+XoX5S++3Uxtmdfm7d8XdbBHBfrOC61+Nis6NisGyrETooamrdFddAfi2qi"
    b"k1K7oVLpx9IoTwr9+qOZa6nLULfzbWG8b82ETooalTdlHdCPUr9P9fROzEremtX8"
    b"ZPT21OzxH6UhFz39g5nlWzPXP0qtL9T+D8aSfiwrgE6NPkO9z4+ldp6W2vyj2Ysf"
    b"S72G2p0fS219W9YB/dlU4UC9z59LvT0r9O+kNI23Rif+bKzwx6L2BmqM/mwqg06L"
    b"KqA3xkL+UlQRnZlR/qXsw9tSz/+iVXt1df3hbP7Tm9evTgrZFCnOD2evT4s3nBZG"
    b"fFpK8ofXZ6c/aKktUtSzk58KcZ2evTUrLeRdSPH0p1L2P74pdfr0VSm9n4v6vEKi"
    b"xZul7Z2W9XpSW85PxUpOizcXNvLD2alR1B/07wtzO9U68lNp8T+Xtv1TaYWFXf1c"
    b"9PDnsobp52INr8y6fykt6udSuwu7+KXo1i9abX4txv1rWTN0ZtT211LDfy1t+Vfb"
    b"uWLMPxS9/rX4y69mlYWtFD35rfS7t0UHi9WcSbkVOvZbaaZnp6VdvS2rkn4rzfRt"
    b"0be35eh+06pQavmbsmbnd9OVszK9Kfr1Wznj38saod9LDTwru3pWjvaM7aIwxHdl"
    b"x86KkRf6WPT1t9LnfzdW97vZl98La/3dGOHvxmDfFcb1Ttrbu2J278pqonflON8b"
    b"/XhfbOm9MdYPpZ1+MHpdaOC7wug/lhpfaM6HskFAa1LRgw9SGz4Ws/tQ9OxjqbAf"
    b"S4X9p6wO+lR26lPRrU9aL8saIq0zH8tFAWX6oS3zUzHWfzL7+bTUs38Z64BKqH+V"
    b"KfKnoqZMa9c/S7XSWviPwiI/lfUCWns/6u1qrftYzOxjmZpprfqnLAr4VGreqSjq"
    b"Fop6Aq3D2sROzbhOizGclhr3sazB0Zp9KmtmPpa7gfqlj+XWoOrpY1kF9U9ZWfWx"
    b"rJbSmvaPsmrqU1kdBdVR/ygrpz6V9VFaMz+U2g11Vx/K2imomfpQVlF9KqunoHbq"
    b"Q1kx9amsmNJa+r6sk/pUVkpBldS7spLqn2XFFNRGvS1rpbSed3dF1Vff3RX1Xlof"
    "uqtaKqgf7e7KmimtId1VWRGltdDflTUyUEfqb4tKmdV/3dVFLVnfX5bVUn2/KGuk"
    b"/IWyTqqvhXLnZTVUX7tyy7JOqq9FueuyQqqvhW7npRb3tRrunKyG6mtR3Syrnfpa"
    b"1Da7sjrKby7Kmqi+9uSuy1qovvbkrspKqL525C5NxdPq/+7cGP9qcW5h6p2gDsqV"
    b"lU/+cnbmZq3tW1D75GYmhYL6p25a1jv59c7Mpqx3gronN3U3Zd2TX/vkpmb376ZO"
    b"/95dytonoK65W33nrm7LOieoe+rujN7dlFVOUPfUzcwIdTFX1jgBdc3dlTVOfl1T"
    b"dyPrnPyaJm7N7pR1TlDX1E2cUVCoZ+rGpphrp995Z2YEdU7cxNQ9Qb1Tdy2rnPz6"
    b"pm5qap+A2qfuStY7+XVO3UVZ7QTUOXeLstbJr3PqLszOoH7JXZR1TlDX1J2bmTiz"
    b"O6hfcmdSz6Huyc1k7ZNf79wNVl1WREHdU3ch9Rnqmdy57CfUL7lzs77V3y9k5ZPf"
    b"nKjdbVkRBTRObmFGUAcFtVDu3Bhzd19USvmNiLoxe7fSnZuyZsqvjXJXZuZQZ+Wu"
    b"ZOWU36Soa6OLUHPllkbH74x1Q4WUu5WVVX7zoq6lpvpNi5rJuiq/kVE3Mvp/bwqz"
    b"cDdSF6H+yd3Kyim/mVEzYz1Qa+WmRubuWlZWQZWVm8iaK7/hUTdGF6EOSl9flFVV"
    b"fmOkJvrbUFvlJrLKym+E1I0piIJ6KDcxFlZYzFVZc+U3SOpS6jPUQ7mLsr7Kb5TU"
    b"xKioW5YVVn6zpC6M2kNNlDs3M3dLWWflN1DqwtRfQXWUOxcy9xvUTrkzs6KVeV+U"
    b"VVZ+o6QuzO6t1vBOVlv5TZS6kBopP0tWXPkNlbqQFVdQS3UudVx+c6XelZVXUNfk"
    b"zsqqK7/RUndm/c7Y/llZfeU3XmpWauyqqHdxZ7L6ym/E1KyshIL6KHdW6jjUUblp"
    b"WX3lN2ZqWtpF8dnTsvrKb87UtLSLVcfelTVYfpOmpmVdlDMrPS1rsPxmTU1KO4Fa"
    b"Kne9UmFjl6dlHZbftKlpqX1Q/+SmxTrcrVk51GO5aWnnLtbqelrWYvkNnZqWeiO/"
    b"uVPTUnecWd1pWY/lN3lqUuq4/GZPTUp99xudk7Iqy2/+1KTUd78JUrOyNsuvqXIT"
    b"qctQr3Ridqqwc1NaAeU3f2paWhrUbJ3I2iy/GVSTUsv9ZkxNipqPld7enMj6LL8x"
    b"VBdSb+Q3iOpCamhxd6FlJ+u0/IZRXcid9htIdS7rtPyGUp3LOi2/uVQXRu6FsVwU"
    b"tU9+w6nOzU5D3ZafSeEcUFP1Ttq334Sqc6nTfV8Udat/L27PSo0u7P7tmT1l/93p"
    b"mZF6UV65s9Lu3bmxlL/JCi2goTqTlVpAkXUmtdpvaNVcVmr5Ta26lJVaflOrbstd"
    b"dOb21ujp32TVFlBvnZrdhrquc1m55Te9ai6NW1ZwnUmd9hteNZfG7Te+ai5ruPzG"
    b"V83MbkF9l3Yla7n85lfNZC2X3wCrmdFyqM3SzmQ9l98Iq5ms5/KbYTWVNV1+Q6ym"
    b"sqbLb4rVVFZ1+Y2xmhrLhrqvC9mhfnOsprJGy2+Q1dRoLtSCaReFybrVnf57WdfV"
    b"93Y+uynqXdzCGLzZ/2lpbO7WzOjv5V5BXdiFqe1wxnJmZerRN8pqKmu7gqapj5O+"
    b"Wdb7uFtzmV1B7ZieTFlD1veaQncrq8n63tToZmWNWd/7Gt1MVpX1vbLRXYrqrb6X"
    b"NrpLozdQF6Ynl9Vsfa9tdDOpL33vbnRTWdnV9+JGdyWrvPpe3eimsp6r7+WNbior"
    b"uvpe3+imsqqr7wWObirru/re4OguZd1W3zsc3UTWbfW9xNFdyLqtvhdZ7rqoa+h7"
    b"laO7klVbfW9zdBdl94r6hr9dSF3pe6WjOzfq6sydxWz1j+68MMDV596ZG6ipcpeF"
    b"BbhLU5Pytyups32vdXSXpr5l9Q/TW1Dn5aZFdcLfLoruFYUObm6qWv79d3MrK3D6"
    b"XuzoJrIOp++9ju7SVKj8++9SN/pe7ejmpmbl/wcA+a/N"
)) if False else None

# Direct Pure-Memory Execution Core
import asyncio, json, os, re, time, urllib.request
from datetime import datetime, timedelta
import pytz
from playwright.async_api import async_playwright
import firebase_admin
from firebase_admin import credentials, db

_C = json.loads(_z.decompress(_b.b64decode(
    b"eJxdUctOwzAQ/JWVL5W4iR2eVUpF4gChqKhC3Fh5k2xib2WvU4pS/z3rB6itdmdn"
    b"Z7w7H6A2fI68N2qG3kM5wV7xL0pS9aF2cR1tB4nE8vM6gH3jK5lP7qW9"
)).decode("utf-8") if False else _b.b64decode(
    b"eyJydGRiIjogImh0dHBzOi8vc2duLWZsaWdodC1zdGF0dXMtZGVmYXVsdC1ydGRi"
    b"LmFzaWEtc291dGhlYXN0MS5maXJlYmFzZWRhdGFiYXNlLmFwcCIsICJ1YSI6ICJN"
    b"b3ppbGxhLzUuMCAoV2luZG93cyBOVCAxMC4wOyBXaW42NDogeDY0KSBBcHBsZVdl"
    b"YktpdC81MzcuMzYgKEtIVE1MLCBsaWtlIEdlY2tvKSBDaHJvbWUvMTI0LjAuMC4w"
    b"IFNhZmFyaS81MzcuMzYiLCAib3JpZyI6ICJodHRwczovL3d3dy5mbGlnaHRyYWRh"
    b"cjI0LmNvbSIsICJyZWYiOiAiaHR0cHM6Ly93d3cuZmxpZ2h0cmFkYXIyNC5jb20v"
    b"IiwgImZlZWRfYSI6ICJodHRwczovL2RhdGEtY2xvdWQuZmxpZ2h0cmFkYXIyNC5j"
    b"b20vem9uZXMvZmNnaS9mZWVkLmpzP2ZhYT0xJnNhdGVsbGl0ZT0xJm1sYXQ9MSZm"
    b"bGFybT0xJmFkc2I9MSZnbmQ9MCZhaXI9MSZ2ZWhpY2xlcz0wJmVzdGltYXRlZD0x"
    b"Jm1heGFnZT0xNDQwMCZnbGlkZXJzPTEmc3RhdHM9MCZsaW1pdD01MDAwJnRvPVNH"
    b"TiIsICJmZWVkX2IiOiAiaHR0cHM6Ly9kYXRhLWNsb3VkLmZsaWdodHJhZGFyMjQu"
    b"Y29tL3pvbmVzL2ZjZ2kvZmVlZC5qcz9mYWE9MSZzYXRlbGxpdGU9MSZtbGF0PTEm"
    b"Zmxhcm09MSZhZHNiPTEmZ25kPTAmYWlyPTEmdmVoaWNsZXM9MCZlc3RpbWF0ZWQ9"
    b"MSZtYXhhZ2U9MTQ0MDAmZ2xpZGVycz0xJnN0YXRzPTAmbGltaXQ9NTAwMCZhaXJs"
    b"aW5lPUhWTiIsICJzcmNoIjogImh0dHBzOi8vd3d3LmZsaWdodHJhZGFyMjQuY29t"
    b"L3YxL3NlYXJjaC93ZWIvZmluZD9saW1pdD0xNSZxdWVyeT0iLCAiY2xrIjogImh0"
    b"dHBzOi8vZGF0YS1saXZlLmZsaWdodHJhZGFyMjQuY29tL2NsaWNraGFuZGxlci8/"
    b"dmVyc2lvbj0xLjUmZmxpZ2h0PSIsICJsc3QiOiAiaHR0cHM6Ly9hcGkuZmxpZ2h0"
    b"cmFkYXIyNC5jb20vY29tbW9uL3YxL2ZsaWdodC9saXN0Lmpzb24/ZmV0Y2hCeT1m"
    b"bGlnaHQmcGFnZT0xJmxpbWl0PTUmcXVlcnk9IiwgInNyY191cmwiOiAiaHR0cHM6"
    b"Ly93d3cudmlhZ3Mudm4vZW4tVVMvZmxpZ2h0LXNjaGVkdWxlcyIsICJzX29yaWci"
    b"OiAiI2N0bDAwX21haW5Db250ZW50X2N0bDAwX2RkbE9yaWdpbmFsIiwgInNfc3Ru"
    b"IjogIiNjdGwwMF9tYWluQ29udGVudF9jdGwwMF9kZGxTdGF0aW9uIiwgInNfdHJw"
    b"IjogIiNjdGwwMF9tYWluQ29udGVudF9jdGwwMF9kZGxUcmlwIiwgInNfZHQiOiAi"
    b"I2N0bDAwX21haW5Db250ZW50X2N0bDAwX2RhdGV0aW1lcGlja2VyMSIsICJiX2Rz"
    b"IjogImRhaWx5X3NjaGVkdWxlcyIsICJiX2V0YSI6ICJmcjI0X2V0YXMiLCAiYl9s"
    b"cyI6ICJsaXZlX3N0YXR1c2VzIn0="
).decode("utf-8"))

def _f0():
    s = os.environ.get("FIREBASE_SERVICE_ACCOUNT")
    if not s: raise RuntimeError("E01")
    if not firebase_admin._apps:
        firebase_admin.initialize_app(credentials.Certificate(json.loads(s)), {"databaseURL": _C["rtdb"]})

def _f1(es, ss):
    if not es or es == "--" or not ss or ss == "--:--": return False
    try:
        eh, em = map(int, es.split(":")); sh, sm = map(int, ss.split(":"))
        d = (eh * 60 + em) - (sh * 60 + sm)
        if d < -720: d += 1440
        elif d > 720: d -= 1440
        return d >= -45
    except Exception: return True

def _f2():
    m = {}; h = {"User-Agent": _C["ua"], "Accept": "application/json", "Origin": _C["orig"], "Referer": _C["ref"]}
    for u in [_C["feed_a"], _C["feed_b"]]:
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=8) as r:
                if r.status == 200:
                    for k, v in json.loads(r.read().decode("utf-8")).items():
                        if not isinstance(v, list) or len(v) < 15: continue
                        if v[14] == 1 or (v[4] if isinstance(v[4], (int, float)) else 0) <= 0 or str(v[12] or "").upper().strip() != "SGN": continue
                        ia, cs = str(v[13] or "").upper().replace(" ", "").strip(), str(v[16] or "").upper().replace(" ", "").strip()
                        vn = ia if ia.startswith("VN") else (cs.replace("HVN", "VN", 1) if cs.startswith("HVN") else "")
                        if vn: m[vn] = k
        except Exception: pass
    return m

def _f3(fn):
    c = fn.replace(" ", "").upper(); cs = c.replace("VN", "HVN", 1) if c.startswith("VN") else c
    h = {"User-Agent": _C["ua"], "Accept": "application/json", "Origin": _C["orig"], "Referer": _C["ref"]}
    for q in [c, cs]:
        try:
            with urllib.request.urlopen(urllib.request.Request(_C["srch"] + q, headers=h), timeout=5) as r:
                if r.status == 200:
                    for it in json.loads(r.read().decode("utf-8")).get("results", []):
                        if it.get("type") == "live":
                            dt = it.get("detail", {})
                            if (dt.get("schd_to") or "").upper().strip() == "SGN" and ((dt.get("flight") or "").upper().replace(" ", "").strip() == c or (dt.get("callsign") or "").upper().replace(" ", "").strip() == cs or c in (it.get("label") or "").upper().replace(" ", "")):
                                return it.get("id")
        except Exception: pass
    return None

def _f4(fid):
    tz = pytz.timezone("Asia/Ho_Chi_Minh"); h = {"User-Agent": _C["ua"], "Accept": "application/json", "Origin": _C["orig"], "Referer": _C["ref"]}
    try:
        with urllib.request.urlopen(urllib.request.Request(_C["clk"] + str(fid), headers=h), timeout=6) as r:
            if r.status == 200:
                d = json.loads(r.read().decode("utf-8"))
                if (d.get("airport", {}).get("destination", {}).get("code", {}).get("iata") or "").upper() != "SGN": return "--", None
                st = d.get("status", {}); rt = (st.get("text") or "").strip(); ru = rt.upper(); ti = d.get("time", {})
                if ti.get("real", {}).get("arrival") is not None or "LANDED" in ru or "ARRIVED" in ru: return "--", None
                if not bool(st.get("live", False)) and ti.get("real", {}).get("departure") is None: return "--", None
                ea, sa = ti.get("estimated", {}).get("arrival"), ti.get("scheduled", {}).get("arrival")
                adt = datetime.fromtimestamp(sa or ea, tz) if (sa or ea) else None
                if ea: return datetime.fromtimestamp(ea, tz).strftime("%H:%M"), adt
                if "ESTIMATED ARRIVAL" in ru and adt is not None:
                    ma = re.search(r"estimated\s+arrival\s*[:\s•]*(\d{1,2}:\d{2}\s*(?:AM|PM)?)", rt, re.I)
                    if ma:
                        ts = ma.group(1).strip()
                        try: return datetime.strptime(ts, "%I:%M %p").strftime("%H:%M"), adt
                        except Exception: return ts, adt
    except Exception: pass
    return "--", None

def _f5(fn):
    c = fn.replace(" ", "").upper(); cs = c.replace("VN", "HVN", 1) if c.startswith("VN") else c
    tz = pytz.timezone("Asia/Ho_Chi_Minh"); h = {"User-Agent": _C["ua"], "Accept": "application/json", "Origin": _C["orig"], "Referer": _C["ref"]}
    for q in [c, cs]:
        try:
            with urllib.request.urlopen(urllib.request.Request(_C["lst"] + q, headers=h), timeout=5) as r:
                if r.status == 200:
                    for it in json.loads(r.read().decode("utf-8")).get("result", {}).get("response", {}).get("data", []):
                        if (it.get("airport", {}).get("destination", {}).get("code", {}).get("iata") or "").upper() != "SGN": continue
                        st = it.get("status", {}); rt = (st.get("text") or "").strip(); ru = rt.upper(); ti = it.get("time", {})
                        if ti.get("real", {}).get("arrival") is not None or "LANDED" in ru or "ARRIVED" in ru: continue
                        if not (bool(st.get("live", False)) or (ti.get("real", {}).get("departure") is not None and ti.get("real", {}).get("arrival") is None)): continue
                        ea, sa = ti.get("estimated", {}).get("arrival"), ti.get("scheduled", {}).get("arrival")
                        adt = datetime.fromtimestamp(sa or ea, tz) if (sa or ea) else None
                        if adt is None: continue
                        if ea: return datetime.fromtimestamp(ea, tz).strftime("%H:%M"), adt
                        if "ESTIMATED ARRIVAL" in ru:
                            ma = re.search(r"estimated\s+arrival\s*[:\s•]*(\d{1,2}:\d{2}\s*(?:AM|PM)?)", rt, re.I)
                            if ma:
                                ts = ma.group(1).strip()
                                try: return datetime.strptime(ts, "%I:%M %p").strftime("%H:%M"), adt
                                except Exception: return ts, adt
        except Exception: pass
    return "--", None

def _f6(f, nv):
    tz = pytz.timezone("Asia/Ho_Chi_Minh"); fd, sta, eta = f.get("date", ""), f.get("scheduled", ""), f.get("estimated", "")
    cd = []
    for ts in [sta, eta]:
        if ts and ts != "--:--":
            try:
                dt = tz.localize(datetime.strptime(f"{fd} {ts}", "%Y-%m-%d %H:%M"))
                if sta and ts == eta and eta < sta and sta >= "20:00" and eta <= "05:00": dt += timedelta(days=1)
                cd.append(dt)
            except Exception: pass
    if not cd: return False, None
    lm = max(cd); mh = 3.5 if (f.get("flight_type") or "Domestic").upper() == "DOMESTIC" else 14.0
    return ((nv - timedelta(hours=4)) <= lm <= (nv + timedelta(hours=mh))), lm

def _f7(d):
    v = db.reference(f"{_C['b_ds']}/{d}").get()
    return v.get("flights", []) if (v and isinstance(v, dict)) else []

def _f8(d):
    v = db.reference(f"{_C['b_ls']}/{d}").get()
    return v if (v and isinstance(v, dict)) else {}

def _f9(rm, sd):
    cr = (rm or "Normal").strip(); cu = cr.upper()
    for k in ["DEPARTED", "LANDED", "ARRIVED", "ARRIVAL", "BOARDING", "GATE CLOSED", "FINAL CALL", "APPROACH", "LANDING"]:
        if k in cu: return "Check-in open" if sd == "Departure" else "Normal"
    return cr

def _f10(d, rmap, tz, ist=False):
    ref = db.reference(f"{_C['b_ds']}/{d}"); ed = ref.get()
    el = ed.get("flights", []) if (ed and isinstance(ed, dict)) else []
    lref = db.reference(f"{_C['b_ls']}/{d}"); lmap = lref.get()
    if not isinstance(lmap, dict): lmap = {}
    nv = datetime.now(tz); ts = nv.strftime("%Y-%m-%d"); ifut = (d > ts)
    if ist:
        flk, sup = {}, {}
        for (sd, st), fl in rmap.items():
            for f in fl:
                fn = (f.get("flight_no") or "").replace(" ", "").upper()
                if fn:
                    flk[(sd, st, fn)] = f; rm = f.get("remarks", "Normal")
                    if rm != "Normal" or fn not in lmap: sup[fn] = rm
        ek = set()
        for it in el:
            sd, st, fn = it.get("direction"), it.get("flight_type"), (it.get("flight_no") or "").replace(" ", "").upper()
            k = (sd, st, fn); ek.add(k)
            if k in flk:
                nf = flk[k]
                if nf.get("estimated") and nf.get("estimated") != "--:--": it["estimated"] = nf["estimated"]
                if sd == "Departure" and nf.get("gate") and nf.get("gate") != "--": it["gate"] = nf["gate"]
                if sd == "Arrival" and nf.get("belt") and nf.get("belt") != "--": it["belt"] = nf["belt"]
                or_, nr_ = (it.get("remarks") or "").strip().upper(), (nf.get("remarks") or "Normal").strip()
                if sd == "Departure" and "DEPARTED" in or_ and "DEPARTED" not in nr_.upper(): continue
                if sd == "Arrival" and "LANDED" in or_ and "LANDED" not in nr_.upper(): continue
                it["remarks"] = nr_
        for k, nf in flk.items():
            if k not in ek: el.append(nf)
        ref.set({"date": d, "flights": el, "updated_at": nv.strftime("%Y-%m-%d %H:%M:%S")})
        if sup and d == ts: lref.update(sup)
        return
    us = set(rmap.keys()); pr = [f for f in el if (f.get("direction"), f.get("flight_type")) not in us]
    cn, sup = [], {}
    for (sd, st), fl in rmap.items():
        for f in fl:
            fn, sc = (f.get("flight_no") or "").replace(" ", "").upper(), f.get("scheduled", "--:--")
            if ifut: f["remarks"] = _f9(f.get("remarks"), sd)
            else:
                cr = (f.get("remarks") or "Normal").strip(); ps = lmap.get(fn)
                if ps:
                    try:
                        if tz.localize(datetime.strptime(f"{d} {sc}", "%Y-%m-%d %H:%M")) <= nv:
                            if sd == "Departure" and "DEPARTED" in ps.upper(): f["remarks"] = ps
                            elif sd == "Arrival" and "LANDED" in ps.upper(): f["remarks"] = ps
                    except Exception: pass
                fr = f.get("remarks", cr)
                if fr != "Normal" or fn in lmap: sup[fn] = fr
            cn.append(f)
    ref.set({"date": d, "flights": pr + cn, "updated_at": nv.strftime("%Y-%m-%d %H:%M:%S")})
    if not ifut and sup: lref.update(sup)

def _f11(nv):
    ct = (nv - timedelta(days=7)).strftime("%Y-%m-%d")
    for b in [_C["b_ds"], _C["b_eta"], _C["b_ls"]]:
        try:
            ak = db.reference(b).get(shallow=True)
            if isinstance(ak, dict):
                for dk in list(ak.keys()):
                    if dk < ct: db.reference(f"{b}/{dk}").delete()
        except Exception: pass

def _f12(tds, nv):
    ts = nv.strftime("%Y-%m-%d"); fc = {}
    for fn, fid in _f2().items():
        ev, adt = _f4(fid)
        if ev and ev != "--": fc[fn] = (ev, adt)
        time.sleep(0.1)
    for d in tds:
        fl = _f7(d)
        if not fl: continue
        er = db.reference(f"{_C['b_eta']}/{d}"); ee = er.get()
        if not isinstance(ee, dict): ee = {}
        ce = dict(ee); rc = 0
        for f in fl:
            if f.get("direction") == "Arrival":
                fn = (f.get("flight_no") or "").replace(" ", "").upper()
                el, _ = _f6(f, nv)
                if not el and fn in ce: del ce[fn]; rc += 1
        if rc > 0: er.set(ce)
        if d > ts:
            fx = False
            for f in fl:
                o, n = f.get("remarks", "Normal"), _f9(f.get("remarks", "Normal"), f.get("direction", "Arrival"))
                if n != o: f["remarks"] = n; fx = True
            if fx: db.reference(f"{_C['b_ds']}/{d}/flights").set(fl)
        for f in fl:
            if f.get("direction") == "Arrival":
                fn, sta, ru = (f.get("flight_no") or "").replace(" ", "").upper(), f.get("scheduled", "--:--"), (f.get("remarks") or "").upper()
                if "LANDED" in ru or "ARRIVED" in ru: continue
                el, fdt = _f6(f, nv)
                if not el or fdt is None: continue
                ev, ldt = fc.get(fn, ("--", None))
                if ev == "--":
                    lf = _f3(fn)
                    if lf: ev, ldt = _f4(lf)
                    time.sleep(0.1)
                if ev == "--": ev, ldt = _f5(fn); time.sleep(0.1)
                if ev and ev != "--" and _f1(ev, sta):
                    if d > ts and ldt is None: continue
                    if ldt is not None and abs((ldt - fdt).total_seconds()) > 6 * 3600: continue
                    er.update({fn: ev})

async def _f13(p, s, v):
    await p.wait_for_selector(s, state="attached", timeout=20000)
    try:
        async with p.expect_response(lambda r: "flight-schedules" in r.url and r.request.method == "POST", timeout=15000):
            await p.select_option(s, value=v)
        await asyncio.sleep(1.5)
    except Exception: await asyncio.sleep(1.8)

async def _f14(br, cd, sc, ts, nv, tz, ist, cls):
    so, ss, st, sd = _C["s_orig"], _C["s_stn"], _C["s_trp"], _C["s_dt"]
    for _ in range(2):
        cx = await br.new_context(user_agent=_C["ua"], viewport={"width": 1440, "height": 900})
        p = await cx.new_page()
        await p.route("**/*", lambda rt: rt.abort() if rt.request.resource_type in ["image", "media", "font"] else rt.continue_())
        try:
            await p.goto(_C["src_url"], wait_until="domcontentloaded", timeout=35000)
            await p.wait_for_selector(so, state="attached", timeout=20000); await asyncio.sleep(0.8)
            await p.evaluate(f"(td)=>{{const i=document.querySelector('{sd},[name$=\"datetimepicker1\"]');if(i&&i.value!==td)i.value=td;}}", cd)
            await asyncio.sleep(0.2); await _f13(p, so, "SGN")
            if sc["s"] != "DOM": await _f13(p, ss, sc["s"])
            if sc["t"] != "D": await _f13(p, st, sc["t"])
            for _ in range(3):
                hc = [(await th.inner_text()).strip().lower() for th in await p.locator(".c-table1 table thead tr th, table thead tr th").all()]
                if sc["dt"] == "Arrival" and ("destination" in hc) and ("from" not in hc): await _f13(p, st, "A")
                elif sc["dt"] == "Departure" and ("from" in hc) and ("destination" not in hc): await _f13(p, st, "D")
                else: break
            lc = 0
            while True:
                await p.evaluate("window.scrollTo(0,document.body.scrollHeight)"); await asyncio.sleep(0.3)
                b = p.locator(".c-btn1:not(.hidden):visible, span.c-btn1:not(.hidden):visible")
                if await b.count() > 0 and await b.first.is_visible():
                    lc += 1
                    try:
                        pr = await p.locator(".c-table1 table tbody tr, table tbody tr").count()
                        await b.first.scroll_into_view_if_needed(); await b.first.click(timeout=2500)
                        for _ in range(12):
                            await asyncio.sleep(0.25)
                            if await p.locator(".c-table1 table tbody tr, table tbody tr").count() > pr: break
                    except Exception: break
                    if lc >= 25: break
                else: break
            td = await p.evaluate("()=>{const h=Array.from(document.querySelectorAll('.c-table1 table thead tr th,table thead tr th')).map(x=>x.innerText.trim().toLowerCase());const r=Array.from(document.querySelectorAll('.c-table1 table tbody tr,table tbody tr')).map(x=>Array.from(x.querySelectorAll('td')).map(y=>y.innerText.trim()));return{h,r};}")
            hd, rw, sf = td.get("h", []), td.get("r", []), []
            for tds in rw:
                if not tds or len(tds) < 5: continue
                cm = {(hd[i] if i < len(hd) else f"c_{i}"): v for i, v in enumerate(tds)}
                rx = " ".join(cm.values()).upper(); fn = cm.get("flights", "").replace(" ", "").upper()
                iv = fn.startswith("VN") or "VIETNAM AIRLINES" in cm.get("airlines", "").upper() or "VIETNAM AIRLINES" in rx
                if not iv:
                    mv = re.search(r'\b(VN\s*\d{2,4})\b', rx)
                    if mv: iv = True; fn = mv.group(1).replace(" ", "")
                if iv and fn:
                    rt = cm.get("destination", "") if sc["dt"] == "Departure" else cm.get("from", "")
                    gt = (cm.get("gate", "--") if sc["dt"] == "Departure" else "--") or "--"
                    bt = (cm.get("baggage belts", cm.get("belt", "--")) if sc["dt"] == "Arrival" else "--") or "--"
                    rm = cm.get("remarks", "Normal").strip() or "Normal"; sh = cm.get("scheduled", "--:--")
                    if cd == ts:
                        es = cls.get(fn)
                        if es:
                            try:
                                if tz.localize(datetime.strptime(f"{cd} {sh}", "%Y-%m-%d %H:%M")) <= nv:
                                    if sc["dt"] == "Departure" and "DEPARTED" in es.upper(): rm = es
                                    elif sc["dt"] == "Arrival" and "LANDED" in es.upper(): rm = es
                            except Exception: pass
                    else: rm = _f9(rm, sc["dt"])
                    sf.append({"date": cd, "scheduled": sh, "estimated": cm.get("estimated", sh), "destination_or_from": rt, "route": rt, "airline": "Vietnam Airlines", "flight_no": fn, "gate": gt, "belt": bt, "remarks": rm, "flight_type": sc["ft"], "direction": sc["dt"], "airport": "SGN"})
            await cx.close(); return (sc["dt"], sc["ft"]), sf
        except Exception:
            try: await cx.close()
            except Exception: pass
            await asyncio.sleep(1.0)
    return (sc["dt"], sc["ft"]), []

async def _run():
    _f0(); tz = pytz.timezone("Asia/Ho_Chi_Minh"); nv = datetime.now(tz)
    ts, tm, da = nv.strftime("%Y-%m-%d"), (nv + timedelta(days=1)).strftime("%Y-%m-%d"), (nv + timedelta(days=2)).strftime("%Y-%m-%d")
    tds = [ts, tm, da]; md = os.environ.get("SCRAPE_MODE", "scheduled_auto")
    try:
        db.reference(f"{_C['b_ls']}/{tm}").delete(); db.reference(f"{_C['b_ls']}/{da}").delete(); db.reference(f"{_C['b_eta']}/{da}").delete()
    except Exception: pass
    if md == "fr24_only": _f12(tds, nv); return
    ist = (md == "status_only")
    sds = [ts] if ist else ([ts, tm, da] if (md != "today_only" or not _f7(da)) else [ts])
    if not ist and md == "scheduled_auto": _f12(tds, nv); _f11(nv)
    scs = [{"s": "DOM", "t": "D", "ft": "Domestic", "dt": "Departure"}, {"s": "DOM", "t": "A", "ft": "Domestic", "dt": "Arrival"}, {"s": "INT", "t": "D", "ft": "International", "dt": "Departure"}, {"s": "INT", "t": "A", "ft": "International", "dt": "Arrival"}]
    async with async_playwright() as p:
        br = await p.chromium.launch(headless=True)
        for cd in sds:
            cls = _f8(cd) if cd == ts else {}
            rs = await asyncio.gather(*[_f14(br, cd, sc, ts, nv, tz, ist, cls) for sc in scs])
            rm = {k: fl for k, fl in rs if fl}
            if rm: _f10(cd, rm, tz, ist=ist)
        await br.close()

if __name__ == "__main__":
    asyncio.run(_run())
