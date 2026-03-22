<script>
import { newParagraph, storeParagraphs, isValidParagraph, toMarkdown } from "../utils/paragraph";
import { applyDrag } from "../utils/applyDrag";
import ViewDialogue from "./ViewDialogue.vue";
import ViewParagraph from "./ViewParagraph.vue";
import ViewImportMarkdown from "./ViewImportMarkdown.vue"; 
import JSZip from "jszip"; 

export default {
  components: { ViewDialogue, ViewParagraph, ViewImportMarkdown },

  props: ["initialParagraphs"],

  data() {
    return {
      characters: {},

      importedSprites: {},

      /** @type {import("../paragraph").Paragraph[]} */
      paragraphs: this.initialParagraphs.map(obj =>
        newParagraph(obj.kind, obj.text, obj.characterSpeaking, obj.image)
      ),
      
      /** @type {number | null} */
      currentItem: null,

      isImportingMarkdown: false,
    }
  },

  computed: {
    generatedMarkdown() {
      return this.paragraphs
        .filter(isValidParagraph)
        .map(toMarkdown)
        .join("\n\n");
    }
  },

  watch: {
    // Monitor changes in the paragraphs array and save to localStorage
    paragraphs: storeParagraphs,
  },
    
  async created() {
    // Fetch the base characters from the server
    const baseCharacters = await this.doFetchCharacters();
    
    // Load previously imported characters and sprites from sessionStorage
    const storedChars = sessionStorage.getItem('composer:imported_characters');
    const storedSprites = sessionStorage.getItem('composer:imported_sprites');
    
    const importedChars = storedChars ? JSON.parse(storedChars) : {};
    this.importedSprites = storedSprites ? JSON.parse(storedSprites) : {};

    // Combine base characters with imported characters
    this.characters = { ...baseCharacters, ...importedChars };
  },

  methods: {
    doCreateItem(index, type='dialogue') {
      const nextItems = this.paragraphs.slice();
      index = isNaN(index) ? nextItems.length : index;
      nextItems.splice(index, 0, newParagraph(type));
      this.paragraphs = nextItems;
    },

    doUpdateItem(index, property, value) {
      const nextItem = {...this.paragraphs[index], [property]: value};
      const nextItems = this.paragraphs.slice();
      nextItems.splice(index, 1, nextItem);
      this.paragraphs = nextItems;
    },

    doRemoveItem(index) {
      const proceed = window.confirm("Do you want to delete this paragraph? There's no undo.");
      if (proceed) {
        const nextItems = this.paragraphs.slice();
        nextItems.splice(index, 1);
        this.paragraphs = nextItems;
      }
    },

    handleTextAreaKeydown(index, $event) {
      if ($event.key === "Enter" && $event.ctrlKey) {
        $event.preventDefault();
        this.doCreateItem(index + 1);
      }
    },

    doSelectItem(index) {
      if (index !== null) {
        sessionStorage.setItem("composer:windowY", window.scrollY);
      }
      if (index === null) {
        const savedPosition = sessionStorage.getItem("composer:windowY");
        this.$nextTick(() => {
          if (savedPosition) {
            // Use requestAnimationFrame instead of setTimeout
            requestAnimationFrame(() => {
              window.scrollTo(0, parseInt(savedPosition, 10) || 0);
            });
          }
        });
      }
      this.currentItem = index;
    },

    doClearItems() {
      const proceed = window.confirm("Do you want to delete all the dialogue? There's no undo.");
      if (proceed) {
        this.paragraphs = [newParagraph('dialogue')];
      }
    },

    doFetchCharacters() {
      return window.fetch('/characters.json')
        .then(response => response.json())
    },

    async doFetchSprites(character) {
      // First, check if the character's sprites were imported and stored locally
      if (this.importedSprites[character]) {
        console.log(`Using stored sprites for ${character}`);
        return Promise.resolve(this.importedSprites[character]);
      }

      // Try /characters/ first
      let response = await window.fetch(`/characters/${character}.json`);
      if (response.ok) {
        return response.json();
      }
      // Try /thl-characters/ next
      response = await window.fetch(`/thl-characters/${character}.json`);
      console.log("found thl-characters for", character);
      if (response.ok) {
        return response.json();
      }
      // If neither exists, throw a clear error
      throw new Error(`Failed to fetch sprites for character: ${character}`);
    },

    doDrop(dropResult) {
      this.paragraphs = applyDrag(this.paragraphs, dropResult);
    },

    paragraphIsCommand(text) {
      return text.startsWith("@");
    },

     // In your root component's methods

    async doImportCharacterJson() {
      const jsonUrl = window.prompt(
        "Enter the URL of the character's .json file, or leave blank to upload a file instead.",
        "" // Default value
      );

      // If the user clicks "Cancel"
      if (jsonUrl === null) {
        return; 
      }

      // If the user provided a URL
      if (jsonUrl.trim() !== "") {
        try {
          const response = await fetch(jsonUrl);
          if (!response.ok) {
            throw new Error(`Network response was not ok: ${response.statusText}`);
          }
          const newCharData = await response.json();

          // Derive an ID from the URL's filename
          const filename = jsonUrl.substring(jsonUrl.lastIndexOf('/') + 1);
          const charId = newCharData.id || filename.replace(/\.json$/, '');

          // Process the data using the helper method
          this._processImportedCharacter(newCharData, charId);

        } catch (error) {
          alert("Failed to fetch or parse the JSON file from the URL. Please check the link and try again.");
          console.error("Fetch Error:", error);
        }
      } 
      // If the user left the prompt blank and clicked "OK", open file dialog
      else {
        const input = document.createElement('input');
        input.type = 'file';
        input.accept = '.json';
        input.onchange = () => {
          if (!input.files || input.files.length === 0) return;
          const file = input.files[0];
          const reader = new FileReader();
          reader.onload = () => {
            try {
              const newCharData = JSON.parse(reader.result);
              const charId = newCharData.id || file.name.replace(/\.json$/, '');
              // Process the data using the helper method
              this._processImportedCharacter(newCharData, charId);
            } catch (e) {
              alert('Failed to parse the local JSON file. Please ensure it is valid.');
              console.error(e);
            }
          };
          reader.readAsText(file);
        };
        input.click();
      }
    },

    /**
     * Helper method to process the character data from either a file or a URL.
     */
    _processImportedCharacter(newCharData, charId) {
      const charName = newCharData.name;
      if (!charName) {
        alert('Error: Imported JSON must have a "name" property.');
        return;
      }

      // Update the reactive properties
      this.characters[charId] = charName;
      this.importedSprites[charId] = newCharData;

      // Get existing data from sessionStorage and merge the new data
      const existingChars = JSON.parse(sessionStorage.getItem('composer:imported_characters')) || {};
      const existingSprites = JSON.parse(sessionStorage.getItem('composer:imported_sprites')) || {};

      existingChars[charId] = charName;
      existingSprites[charId] = newCharData;

      // Save the updated data back to sessionStorage
      sessionStorage.setItem('composer:imported_characters', JSON.stringify(existingChars));
      sessionStorage.setItem('composer:imported_sprites', JSON.stringify(existingSprites));

      alert(`Character "${charName}" imported successfully!`);
    },

    /**
     * Parses markdown content into an array of paragraph objects
     */
    parseMarkdown(markdown) {
      const lines = markdown.trim().split(/\n\s*\n/);
      const paragraphs = [];
      const imageRegex = /\[(.*?)\]\(([^)]+)\)([\s\S]*)/;
      const bulletRegex = /\[(.*?)\]\(#bullet\)/;
      const spriteUrlRegex = /\/sprites\/([^\/]+)\//;

      for (const line of lines) {
        const trimmedLine = line.trim();
        if (!trimmedLine) continue;

        const bulletMatch = trimmedLine.match(bulletRegex);
        if (bulletMatch) {
          paragraphs.push(newParagraph('bullet', bulletMatch[1]));
          continue;
        }

        const imageMatch = trimmedLine.match(imageRegex);
        if (imageMatch) {
          const linkText = imageMatch[1];
          const url = imageMatch[2];
          const remainingText = imageMatch[3].trim();
          const fullText = (linkText + ' ' + remainingText).trim();
          let characterSpeaking = '';
          const characterMatch = url.match(spriteUrlRegex);
          if (characterMatch) {
            const charKey = characterMatch[1];
            if (this.characters[charKey]) {
              characterSpeaking = charKey;
            }
          }
          paragraphs.push(newParagraph('dialogue', fullText, characterSpeaking, url));
          continue;
        }
        
        paragraphs.push(newParagraph('dialogue', trimmedLine, ''));
      }
      return paragraphs;
    },

    /**
     * Switches the view to the markdown import page.
     */
    doImportFromMarkdown() {
      this.isImportingMarkdown = true;
    },

    doImportFromRawScript() {
      this.isImportingMarkdown = true;
    },

    /**
     * Parses markdown content into an array of paragraph objects
     */
    parseRawScript(markdown) {
      const lines = markdown.trim().split(/\n\s*\n/);
      const paragraphs = [];
      const dialogueRegex = /(.*?) "(.*?)"/;


      for (const line of lines) {
        const trimmedLine = line.trim();
        if (!trimmedLine) continue;

        const dialogueMatch = trimmedLine.match(dialogueRegex);
        if (dialogueMatch) {
          const characterName = dialogueMatch[1].trim();
          const text = dialogueMatch[2].trim();

          if (!characterName) {
            paragraphs.push(newParagraph('dialogue', text, ''));
            continue;
          }

          let characterSpeaking = this.toggleName(characterName);
          //const filenameToExpressionRegex = /\.\.\/sprites\/([^\/]+)\/([^\/]+)\.png/;
          //const expression = image.match(filenameToExpressionRegex)?.[2] || "neutro";
          
          paragraphs.push(newParagraph('dialogue', text, characterSpeaking, '../sprites/' + characterSpeaking + '/neutro.png'));
          continue;
        }
        
        paragraphs.push(newParagraph('dialogue', trimmedLine, ''));
      }
      return paragraphs;
    },

    doImportRawScript(rawScriptText) {
      if (!rawScriptText || !rawScriptText.trim()) {
        alert("The text area is empty. Please paste some raw script to import.");
        return;
      }
      try {
        //const newParagraphs = this.parseMarkdown(markdownText);
        const newParagraphs = this.parseRawScript(rawScriptText);
        if (window.confirm('This will replace all current paragraphs. Are you sure?')) {
          this.paragraphs = newParagraphs;
          this.isImportingMarkdown = false; // Return to the main dialogue view
        }
      } catch (error) {
        console.error("Failed to parse markdown:", error);
        alert("An error occurred while parsing the markdown. Please check the console for details.");
      }
    },

    /**
     * Processes the markdown text submitted from the import view.
     * @param {string} markdownText - The text from the import textarea.
     */
    doProcessImportedMarkdown(markdownText) {
      if (!markdownText || !markdownText.trim()) {
        alert("The text area is empty. Please paste some markdown to import.");
        return;
      }
      try {
        const newParagraphs = this.parseMarkdown(markdownText);
        if (window.confirm('This will replace all current paragraphs. Are you sure?')) {
          this.paragraphs = newParagraphs;
          this.isImportingMarkdown = false; // Return to the main dialogue view
        }
      } catch (error) {
        console.error("Failed to parse markdown:", error);
        alert("An error occurred while parsing the markdown. Please check the console for details.");
      }
    },
    // 
    /**
     * Cancels the import process and returns to the main dialogue view.
     */
    cancelMarkdownImport() {

      if (confirm('Are you sure you want to go back without saving your changes?')) this.isImportingMarkdown = false;
    },

    toggleName(name) {
      const map = {
        "r":   "reo",
        "p":   "",
        "u":   "ushio",
        "m":   "masateru",
        "sh":  "shouji",
        "ke":  "kei",
        "ka":  "katsuo",
        "su":  "susumu",
        "c":   "chihiro",
        "n":   "naoto",
        "h":   "hiromasa",
        "reo": "r",
        "":    "p",
        "ushio": "u",
        "masateru": "m",
        "shouji": "sh",
        "kei": "ke",
        "katsuo": "ka",
        "susumu": "su",
        "chihiro": "c",
        "naoto": "n",
        "hiromasa": "h"
      }

      return map[name] || name;
    },

    doExportToRenpy() {
      const fileName = "exported_dialogue";
      let renpyContent = "";
      let renpyMemory = {
        charCount: 1,
        activeCast: [],
        nextActivePos: 'f11',
        previousCharacter: null,
        previousExpression: null,
        previousPosition: null,
        secondToLastCharacter: null,
        secondToLastExpression: null,
        secondToLastPosition: null,
      };
      // HELPER FUNCTIONS
      // Helper: Format text for Ren'Py (escapes quotes)
      const formatText = (text) => text.replace(/"/g, '\\"');

      const isLastElement = (array, element) => {
          if (array.length === 0) {
            return false; 
          }
          const lastElement = array[array.length - 1];
          return lastElement === element;
      }

      /** @function * Updates old system of saving previous character, 
       ** adds character to activeCast, 
       ** if character is already an actor, maintain previous position, add to the end of queue
       ** if the new actor has the same char, position and expression as previous return only speech
       ** if its not the same character as previous line, return popDown AND
       ** and return the "show" and "speech" lines */
      const updateRenpyMemory = (char, expr, pos, text) => {

        const cast = renpyMemory.activeCast;
        const index = cast.findIndex(actor => actor.char === char); //Tries to find the character on stage
        const prev = index !== -1 ? cast[index] : null;
        const maintainPos = prev ? prev.pos : pos; //If character on stage, remain old position, otherwise new position
        const newActor = { char, expr, pos: maintainPos, text };

        const isLastToTalk = prev ? isLastElement(cast, prev) : false; //If the character is already on stage, check if they are the last one to talk

        if (prev) cast.splice(index, 1);
        cast.push(newActor);

        const unstagedActor = cast.length > renpyMemory.charCount ? cast.shift() : null; //If adding the new actor exceeds charCount, remove the oldest one 

        const popDownAndHide = unstagedActor ? `# unstagedActor\nshow ${unstagedActor.char} ${unstagedActor.expr} at t${unstagedActor.pos.slice(1)}\nhide ${unstagedActor.char} with dissolve\n` : '';

        //const lastActor = cast[cast.length - 1];

        cast[cast.length - 1].pos = unstagedActor ? unstagedActor.pos : cast[cast.length - 1].pos; //If we had to remove an actor, the new actor takes their position
        const finalPos = cast[cast.length - 1].pos; //The position that the new actor will take on stage, either the old position of the character if they were already on stage, or the new position defined in the script

        //STATE CHANGED: New actor on stage OR Actor has a new expresion OR Actor has a new position OR Actor was not the last one to talk
        const stateChanged = !prev || prev.expr !== expr || prev.pos !== pos || !isLastToTalk;
        const lastActor = cast.length > 1 ? cast[cast.length - 2] : null;
        if (lastActor === null) console.log(lastActor);
        const popDown = isLastToTalk || lastActor === null ? '' : `#!isLastToTalk\nshow ${lastActor?.char} ${lastActor?.expr} at t${lastActor?.pos.slice(1)}\n`;
        const dialogue = `${char} "${formatText(text)}"\n`;

        const previous = popDownAndHide ? popDownAndHide + popDown : popDown;

        return stateChanged 
          ? `${previous}show ${char} ${expr} at ${finalPos}\n${dialogue}` 
          : dialogue;
      };
    
      // MAIN LOGIC: iterate through paragraphs and paste onto the .rpy file
      this.paragraphs.forEach(p => {
      
        // 2. Handle Non-Dialogue or Unknown Characters
        const rawName = this.characters[p.characterSpeaking] || "Unknown";
        if (p.kind !== 'dialogue' || rawName === "Unknown") {
          // CASE A: Narration, character-less
          if (p.text.startsWith('\"')) { renpyContent += `p "${formatText(p.text)}"\n`; return;}
          
          // COMMANDS
          if (p.text.startsWith("#/")) {

            //CASE B: BGM commands 
            if (p.text.startsWith("#/bgm ")) {
              const bgmId = p.text.substring(6).trim();
              renpyContent += `play music ${bgmId}\n`;
              return;
            } 
            
            if (p.text.startsWith("#/stopbgm")) {
              renpyContent += `stop music\n`;
              return;
            }

            //CASE C: Number of characters in the scene
            if (p.text.startsWith("#/char ")) {
              const charCount = p.text.substring(7).trim();
              renpyContent += `# charCount changed from ${renpyMemory.charCount} to ${charCount}\n`;
              const previousCharCount = String(+renpyMemory.charCount + 1); //Add one to the previous char count to account for the fact that the new character will be added after this line is processed, so the new char count takes effect on the next line
              renpyMemory.charCount = charCount;
              renpyMemory.activeCast?.forEach(actor => {
                renpyContent += `show ${actor.char} ${actor.expr} at t${charCount}${actor.pos.slice(2)}\n`;
                actor.pos = `f${charCount}${actor.pos.slice(2)}`;
              })
              renpyMemory.nextActivePos = 'f' + charCount + previousCharCount; //Resets position of new characters to the default for the current char count
              return;
            }

            //CASE D: Background change
            if (p.text.startsWith("#/bg ")) {
              const bgName = p.text.substring(5).trim();
              renpyContent += `scene ${bgName} with dissolve\n`;
              return;
            }
            return;
          }

          // CASE E: Default case is probably (!) an explicit name tag

          // example of explicit name tags
          // everyone "Hi!"
          // appropriate action is to turn the text into
          // "everyone" "Hi!"
            if (p.characterSpeaking !== '') {
              renpyContent += `"${p.characterSpeaking}" "${formatText(p.text)}"\n`;
              return;
            }
            renpyContent += `${p.text}\n`
            return;
        }
      
        // 3. Extract Metadata
        const charName = this.toggleName(rawName.toLowerCase());
        const imgMatch = p.image?.match(/\.\.\/sprites\/([^\/]+)\/([^\/]+)\.png/);
        const expression = imgMatch?.[2] || "neutro";
      
        // 4. Logic Branching

        renpyContent += updateRenpyMemory(charName, expression, renpyMemory.nextActivePos, p.text);
      });
    
      this.downloadFile(renpyContent, fileName);
    },

    // Extracted download logic to keep the main function clean
    downloadFile(content, fileName) {
      const blob = new Blob([content], { type: "text/plain" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `${fileName}.rpy`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    },

    doExportToCSV() {
      const fileName = "s11_b_queerkumi_a0_d035_m010_010";

      let csvContent = "Int (1),Int (2),String (3),String (4),String (5),String (6),String (7),String (8),String (9),String (10),String (11),String (12)\n";

      let luaContent = "";
      luaContent += `require(\"include\")\nfunction ${fileName}()\n`;
      luaContent += `\tField_Talk_Start(\"${fileName}\")\n`;

      let index = 0;
      for (let p of this.paragraphs) {
        let text = "";
        text += p.text.replace(/,/g, ' ');

        if (this.paragraphIsCommand(text)) {
          text.replace(/@/g, '');
          text = text.toLowerCase();

          const regexPlayBGM =  /playbgm\((\d+)\)/;
          let matchResult = text.match(regexPlayBGM);
          const songID = matchResult ? matchResult[1] : null;
          if (songID) { luaContent += `\tPlayEventBGM(${songID})\n`; continue;}
    
          if (text.match(stopbgm)) { luaContent += `StopBGM(1)\n`; continue;}

          continue; 
        }

       
        const character = p.characterSpeaking.trim() === "" ? "305" : p.characterSpeaking;
        let pic_voice = "pic_voice";
        if (character === "305") {
          text += "{fc(57e4f1)";
        }
        
        if (character === "305") {
          text += "}";
          pic_voice = "";
        }
        csvContent += `${(index + 1) * 10},${character},${text},${pic_voice},${text}\n`;
        //get the image id
        const image = p.image;
        const regex = /_(\d{4})\.png/;
        const matchResult = image?.match(regex);
        const imageID = matchResult ? matchResult[1] : null;
        if (character != "305") luaContent += `\tCameraMoveChrAutoSetEnv(EVENT_CAMERA_MOVE_TIME, KAGENSOKU_3, DOF_NAME, DOF_START_TIME)\n`;
        if (character != "305") luaContent += `\tChangeChrPicture(${character.toUpperCase()}, ${imageID})\n`
        luaContent += `\tMessage(${(index + 1 ) * 10})\n`
        index++;
      };


      luaContent += `\tField_Talk_End(1)\nend\nfunction main()\n\t${fileName}()\nend`;

      

      /*
        for each p. 
        you add 
          //gimmick being those little reactions sprites can have
          if (isGimmick) += CameraMoveChrManualSetEnv(${character}, EVENT_CAMERA_MOVE_TIME, KAGENSOKU_3, DOF_NAME, DOF_START_TIME)
          else += CameraMoveChrAutoSetEnv(EVENT_CAMERA_MOVE_TIME, KAGENSOKU_3, DOF_NAME, DOF_START_TIME)
          ChangeChrPicture(${character}, ${image})
          if (isGimmick) += EventCharacter{gimmick}(${character})
          Message(${index})

        these should be the default but THERE SHOULD WAYS TO HAVE THE FOLLOWING COMMANDS
        something like if p.text.startsWith("@")
            and then a switchCase for @bgm TALK_TALK
            @start_default_camera 
            @fade field
            @fade black
        += PlayEventBGM(${bgmId})
        cameraType1 = "com01_railcam"
        cameraType2 = "followCam_loc_01_01"
        += Field.SetTalkCamera("${cameraType1}, ${cameraType2}")
        += StartTalkCamera(true)
        += FadeIfNeeded(EVENT_KINDS_FIELD)

        if (isBGMPlaying) += StopBGM(1)
        += MessageClose()
        += FadeIfNeeded(EVENT_KINDS_BLACK)

        AND we have stuff if takumi is talking:

        OpenWipe(1, EVENT_WIPE_CAMERA_DEFAULT)
        Window.ChangeWipeEqualizer(true)
        CloseWipe()
          
      */
      

    
      const zip = new JSZip();
  
      

      zip.file(`${fileName}.csv`, csvContent);
    
      zip.file(`${fileName}.lua`, luaContent);
    
      zip.generateAsync({ type: "blob" }).then((blob) => {
        const link = document.createElement("a");
        link.href = URL.createObjectURL(blob);
        link.setAttribute("download", `${fileName}.zip`);
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
      });
    },
  },
}
</script>

<template>
  <ViewImportMarkdown 
    v-if="isImportingMarkdown"
    :initial-content="generatedMarkdown"
  />

  <ViewDialogue v-else-if="currentItem === null"
    :items="paragraphs"
  />

  <ViewParagraph v-else
    :index="currentItem"
  />
</template>
