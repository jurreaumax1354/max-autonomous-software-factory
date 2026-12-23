import SwiftUI
import JavaScriptCore
import CryptoKit

private struct Save: Codable {
    let payload: String
    let digest: Data
    init(_ value: String) {
        payload = value
        digest = Data(SHA256.hash(data: Data(value.utf8)))
    }
}

private struct Frame: Decodable {
    struct Cell: Decodable {
        let player, guide, obstacle: Bool
        var label: String {
            if player { return guide ? "Explorer and guide" : "Explorer" }
            return guide ? "Guide" : obstacle ? "Rock" : "Path"
        }
    }
    let save, reply, event: String
    let cells: [Cell]
    let x, y, reputation, visits, hour: Int
}

@MainActor
private final class World: ObservableObject {
    enum Fault: Error { case engine, invalidFrame }
    @Published private(set) var frame: Frame?
    @Published private(set) var error: String?
    private var context: JSContext?
    private let slot = URL.applicationSupportDirectory.appendingPathComponent("world.json")

    init() {
        load()
    }

    func load() {
        do {
            guard let js = JSContext(), let url = Bundle.main.url(forResource: "engine", withExtension: "js")
                else { throw Fault.engine }
            js.evaluateScript(try String(contentsOf: url, encoding: .utf8))
            guard js.exception == nil else { throw Fault.engine }
            try FileManager.default.createDirectory(at: slot.deletingLastPathComponent(),
                                                     withIntermediateDirectories: true)
            context = js
            run("open")
        } catch {
            self.error = "World engine unavailable."
        }
    }

    func run(_ action: String) {
        do {
            guard let js = context else { throw Fault.engine }
            var payload = frame?.save ?? ""
            if action == "open" {
                do {
                    let saved = try JSONDecoder().decode(Save.self, from: Data(contentsOf: slot))
                    payload = saved.payload
                    guard !payload.isEmpty, Save(payload).digest == saved.digest else { throw Fault.invalidFrame }
                } catch CocoaError.fileReadNoSuchFile {
                    // Only a missing file permits a new world. Protected data may be temporarily unreadable.
                    payload = ""
                }
            }
            js.exception = nil
            let args: [Any] = [action, payload, floor(Date().timeIntervalSince1970 * 1000)]
            guard let value = js.objectForKeyedSubscript("proofWorld")?.call(withArguments: args),
                  js.exception == nil, value.isString, let response = value.toString()
                else { throw Fault.engine }
            let next = try JSONDecoder().decode(Frame.self, from: Data(response.utf8))
            guard next.cells.count == 49, !next.save.isEmpty else { throw Fault.invalidFrame }
            if next.save != payload {
                let bytes = try JSONEncoder().encode(Save(next.save))
                try bytes.write(to: slot, options: [.atomic, .completeFileProtection])
            }
            frame = next
            error = nil
        } catch {
            self.error = "World action or save failed. Previous state retained."
        }
    }
}

@main
@MainActor
struct ProofWorld: App {
    @StateObject private var world = World()
    var body: some Scene {
        WindowGroup {
            ScrollView {
                VStack(spacing: 12) {
                    Text("Proof World").font(.largeTitle.bold())
                    if let error = world.error { Text(error).foregroundColor(.red) }
                    if let f = world.frame {
                        Text("Hour \(f.hour) · Explorer \(f.x), \(f.y)")
                        LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 3), count: 7),
                                  spacing: 3) {
                            ForEach(0..<49, id: \.self) { i in
                                let c = f.cells[i]
                                RoundedRectangle(cornerRadius: 5)
                                    .fill(c.obstacle ? Color.gray : Color.teal.opacity(0.18))
                                    .aspectRatio(1, contentMode: .fit)
                                    .overlay(Text(c.player ? "🧭" : c.guide ? "⭐" : ""))
                                    .accessibilityLabel("\(c.label), \(i % 7), \(i / 7)")
                            }
                        }.frame(maxWidth: 420)
                        Text("Visits \(f.visits) · Reputation \(f.reputation)")
                        Text(f.reply)
                        Text(f.event).font(.footnote)
                        ForEach([["north"], ["west", "south", "east"], ["greet", "help"],
                                 ["advance", "enter"]], id: \.self) { row in
                            HStack {
                                ForEach(row, id: \.self) { action in
                                    Button(action.capitalized) { world.run(action) }
                                }
                            }
                        }.buttonStyle(.borderedProminent).controlSize(.large)
                    } else {
                        Button("Retry load") { world.load() }
                    }
                }.padding()
            }
        }
    }
}
