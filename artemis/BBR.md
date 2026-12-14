# TCP BBRv3 for the muzel 6.18 build

The port targets GrapheneOS kernel_common-6.18 revision
2938dcca8d10a2af70d0739f83412a202ffdaabb. It is based on the
[CachyOS 6.18 patch by Eric Naim](https://github.com/CachyOS/kernel-patches/blob/4015bbcac0d77539d867f069d777b223dcb21a33/6.18/0002-bbr3.patch)
(SHA-256 31660b5d4ce1492bd24177dbf1e7cf83b85ec28b2cbba1a4e083cb0e830eb73f)
and [Google BBR v3](https://github.com/google/bbr/tree/90210de4b779d40496dee0b89081780eeddf2a60).
Upstream file licenses and credits apply.

The ACK port retains the two WRITE_ONCE updates to snd_ssthresh, uses bit 5
for the CE-event request so AccECN flags keep their existing values, preserves
the Android reserved field, and omits the out-of-range 256 flag for 8-bit
tcpi_options. The default is bbr when built in. CUBIC remains selectable.
Neither the queue discipline nor Android network settings are changed.

The TCP changes include larger congestion control storage and modified internal
interfaces. Use only a matching kernel and rebuilt modules. A compilation check
does not establish compatibility with external vendor modules. Before deployment
verify module loading, device boot and TCP transfers on Wi-Fi and cellular.
Check net.ipv4.tcp_congestion_control after Android starts and after changing
networks. Userspace can override the kernel default. The sysctl name bbr alone
does not identify the version.
