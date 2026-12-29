include $(TOPDIR)/rules.mk

PKG_NAME:=tr3000-toggle
PKG_RELEASE:=7

include $(INCLUDE_DIR)/package.mk

define Package/tr3000-toggle
  SECTION:=utils
  CATEGORY:=Utilities
  TITLE:=Cudy TR3000 side switch and RESET key control
  DEPENDS:=+kmod-gpio-button-hotplug +luci-base +ucode-mod-fs +ucode-mod-uci
  PKGARCH:=all
endef

define Package/tr3000-toggle/description
  Controls the TR3000 side switch (BTN_0 / GPIO0) and RESET key gestures:
  toggle LED / WiFi / reboot, with multi-click support.
endef

define Build/Compile
endef

define Package/tr3000-toggle/conffiles
/etc/config/tr3000-toggle
endef

define Package/tr3000-toggle/install
	$(INSTALL_DIR) $(1)/www/luci-static/resources/view $(1)/usr/share/luci/menu.d $(1)/usr/share/rpcd/acl.d
	$(INSTALL_DATA) ./files/www/luci-static/resources/view/tr3000-toggle.js $(1)/www/luci-static/resources/view/
	$(INSTALL_DATA) ./files/www/luci-static/resources/view/tr3000-toggle.css $(1)/www/luci-static/resources/view/
	$(INSTALL_DIR) $(1)/usr/share/ucode/luci/controller
	$(INSTALL_DATA) ./files/usr/share/ucode/luci/controller/tr3000_toggle.uc $(1)/usr/share/ucode/luci/controller/
	$(INSTALL_DATA) ./files/usr/share/luci/menu.d/tr3000-toggle.json $(1)/usr/share/luci/menu.d/
	$(INSTALL_DATA) ./files/usr/share/rpcd/acl.d/luci-app-tr3000-toggle.json $(1)/usr/share/rpcd/acl.d/
	$(INSTALL_DIR) $(1)/etc/init.d $(1)/etc/config $(1)/etc/uci-defaults
	$(INSTALL_DIR) $(1)/etc/rc.button $(1)/usr/sbin $(1)/usr/libexec
	$(INSTALL_DIR) $(1)/etc/tr3000-toggle.d
	$(INSTALL_BIN) ./files/etc/init.d/tr3000-toggle $(1)/etc/init.d/
	$(INSTALL_CONF) ./files/etc/config/tr3000-toggle $(1)/etc/config/
	$(INSTALL_BIN) ./files/etc/uci-defaults/99-tr3000-toggle $(1)/etc/uci-defaults/
	$(INSTALL_BIN) ./files/etc/rc.button/BTN_0 $(1)/etc/rc.button/
	$(INSTALL_BIN) ./files/usr/sbin/tr3000-toggle-apply $(1)/usr/sbin/
	$(INSTALL_BIN) ./files/usr/sbin/tr3000-toggle-proxy $(1)/usr/sbin/
	$(INSTALL_BIN) ./files/usr/sbin/tr3000-toggle-wifi $(1)/usr/sbin/
	$(INSTALL_BIN) ./files/usr/sbin/tr3000-toggle-sync $(1)/usr/sbin/
	$(INSTALL_BIN) ./files/usr/sbin/tr3000-reset-control $(1)/usr/sbin/
	$(INSTALL_BIN) ./files/usr/libexec/tr3000-reset-button $(1)/usr/libexec/
	$(INSTALL_BIN) ./files/usr/libexec/tr3000-delay $(1)/usr/libexec/
	$(INSTALL_DATA) ./files/etc/tr3000-toggle.d/high.example $(1)/etc/tr3000-toggle.d/
	$(INSTALL_DATA) ./files/etc/tr3000-toggle.d/low.example $(1)/etc/tr3000-toggle.d/
endef

$(eval $(call BuildPackage,tr3000-toggle))
