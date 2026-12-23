"""Reviewed U05 source templates. Never open arbitrary Xcode projects or schemes."""

PROJECT = "Fixture.xcodeproj/project.pbxproj"
SOURCES = {
    "Fixture.swift": b"""import UIKit
@main class App: UIResponder, UIApplicationDelegate {
    var window: UIWindow?
    func application(_ application: UIApplication,
        didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        let w = UIWindow(frame: UIScreen.main.bounds)
        w.rootViewController = UIViewController()
        w.rootViewController?.view.backgroundColor = .systemBlue
        window = w
        w.makeKeyAndVisible()
        return true
    }
}
""",
    "main.m": b"""#import <UIKit/UIKit.h>
@interface App : UIResponder <UIApplicationDelegate>
@property(strong, nonatomic) UIWindow *window;
@end
@implementation App
- (BOOL)application:(UIApplication *)app didFinishLaunchingWithOptions:(NSDictionary *)options {
    self.window = [[UIWindow alloc] initWithFrame:UIScreen.mainScreen.bounds];
    self.window.rootViewController = [UIViewController new];
    self.window.rootViewController.view.backgroundColor = UIColor.systemBlueColor;
    [self.window makeKeyAndVisible];
    return YES;
}
@end
int main(int argc, char **argv) {
    @autoreleasepool { return UIApplicationMain(argc, argv, nil, NSStringFromClass(App.class)); }
}
""",
}


def project(source):
    """Single target, no shell phases, plug-ins, dependency fetching or custom settings."""
    kind = "swift" if source == "Fixture.swift" else "c.objc"
    return f"""// !$*UTF8*$!
{{
 archiveVersion = 1;
 classes = {{}};
 objectVersion = 56;
 objects = {{
  000000000000000000000001 = {{isa = PBXProject; buildConfigurationList = 000000000000000000000002;
   compatibilityVersion = "Xcode 14.0"; developmentRegion = en; knownRegions = (en, Base);
   mainGroup = 000000000000000000000003; productRefGroup = 000000000000000000000004;
   targets = (000000000000000000000005); }};
  000000000000000000000002 = {{isa = XCConfigurationList; buildConfigurations = (000000000000000000000006); defaultConfigurationName = Release; }};
  000000000000000000000003 = {{isa = PBXGroup; children = (000000000000000000000007, 000000000000000000000008, 000000000000000000000004); sourceTree = "<group>"; }};
  000000000000000000000004 = {{isa = PBXGroup; children = (000000000000000000000009); name = Products; sourceTree = "<group>"; }};
  000000000000000000000005 = {{isa = PBXNativeTarget; name = Fixture; productName = Fixture;
   productReference = 000000000000000000000009; productType = "com.apple.product-type.application";
   buildConfigurationList = 00000000000000000000000A; buildRules = (); dependencies = ();
   buildPhases = (00000000000000000000000B,00000000000000000000000C); }};
  000000000000000000000006 = {{isa = XCBuildConfiguration; name = Release; buildSettings = {{
    SDKROOT = iphoneos; IPHONEOS_DEPLOYMENT_TARGET = 16.0; CLANG_ENABLE_OBJC_ARC = YES; SWIFT_VERSION = 5.0;
  }}; }};
  000000000000000000000007 = {{isa = PBXFileReference; lastKnownFileType = sourcecode.{kind}; path = {source}; sourceTree = "<group>"; }};
  000000000000000000000008 = {{isa = PBXFileReference; lastKnownFileType = folder.assetcatalog; path = Assets.xcassets; sourceTree = "<group>"; }};
  000000000000000000000009 = {{isa = PBXFileReference; explicitFileType = wrapper.application; path = Fixture.app; sourceTree = BUILT_PRODUCTS_DIR; }};
  00000000000000000000000A = {{isa = XCConfigurationList; buildConfigurations = (00000000000000000000000D); defaultConfigurationName = Release; }};
  00000000000000000000000B = {{isa = PBXSourcesBuildPhase; buildActionMask = 2147483647; files = (00000000000000000000000E); runOnlyForDeploymentPostprocessing = 0; }};
  00000000000000000000000C = {{isa = PBXResourcesBuildPhase; buildActionMask = 2147483647; files = (00000000000000000000000F); runOnlyForDeploymentPostprocessing = 0; }};
  00000000000000000000000D = {{isa = XCBuildConfiguration; name = Release; buildSettings = {{
    INFOPLIST_FILE = Info.plist; PRODUCT_NAME = Fixture; ASSETCATALOG_COMPILER_APPICON_NAME = AppIcon;
    TARGETED_DEVICE_FAMILY = 1; SKIP_INSTALL = NO; OTHER_LDFLAGS = ("-framework", UIKit);
  }}; }};
  00000000000000000000000E = {{isa = PBXBuildFile; fileRef = 000000000000000000000007; }};
  00000000000000000000000F = {{isa = PBXBuildFile; fileRef = 000000000000000000000008; }};
 }};
 rootObject = 000000000000000000000001;
}}
""".encode()
