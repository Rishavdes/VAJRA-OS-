/*
 * =====================================================================================
 *  VAJRA menu  -  a MenuItemInterface, exactly like the built-in RFMenu
 * =====================================================================================
 *  Modelled on src/core/menu_items/RFMenu.{h,cpp}, which is the real pattern:
 *     class XMenu : public MenuItemInterface { XMenu() : MenuItemInterface("Name") {} ... }
 *     optionsMenu() fills the global `options` vector and calls
 *     loopOptions(options, MENU_TYPE_SUBMENU, "Title");
 *  Icons are drawn straight to `tft`, so they use vajra_fillRect() below rather
 *  than assuming anything about the display backend.
 * =====================================================================================
 */

#ifndef __VAJRA_MENU_H__
#define __VAJRA_MENU_H__

#include <MenuItemInterface.h>

class VajraMenu : public MenuItemInterface {
public:
    VajraMenu() : MenuItemInterface("VAJRA") {}

    void optionsMenu(void);
    void drawIcon(float scale);
    bool hasTheme() { return false; } // no theme images shipped
    const String &themePath() override;

private:
    void signalMenu(void);
    void comboMenu(void);
    void rfAuditMenu(void);
    void siteSurvey(void);
    void vnaSweep(void);
    void selfVerify(void);
    void loraLogger(void);
    void bridgeDemo(void);
    void seamTest(void);
    void lanRecon(void);
    void camCheck(void);
    void hapticsMenu(void);
    void oledMenu(void);
    void moduleMenu(void);
};

// No global singleton: MainMenu owns the single instance (see src/core/main_menu.h),
// which is the same pattern RFMenu and every other Bruce menu follows.

#endif
