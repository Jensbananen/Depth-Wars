using UnityEngine;
using UnityEditor;
using System.Collections.Generic;

// Puts the models from Assets/Models/Towers in the tower prefabs, instead of the blocks they were built from.
// Every model has a "Base" (on the ground) and a "Head" (turns towards the enemies, goes under the HeadPivot).
// Happens by itself after the scripts load and after a model is imported again,
// and by hand with Depth Wars > Apply Tower Models.
[InitializeOnLoad]
public static class TowerModels
{
    private const string PrefabFolder = "Assets/Prefabs/Entities/Towers/";
    private const string ModelFolder = "Assets/Models/Towers/";
    private const string BaseName = "Model Base";
    private const string HeadName = "Model Head";

    // Prefab name and the name of its model
    private static readonly Dictionary<string, string> Models = new Dictionary<string, string>
    {
        { "Basic", "Archerfish" },
        { "Melee", "Shark" },
        { "Sniper", "PistolShrimp" },
        { "Gatling", "Lionfish" },
        { "Splash", "Pufferfish" },
        { "Slow", "Octopus" },
        { "Railgunner", "ElectricEel" },
        { "Poison", "Jellyfish" },
        { "Booster", "Dolphin" },
        { "Farm", "Oyster" },
        { "Barracks", "SeaAnemone" },
    };

    static TowerModels()
    {
        // Not during the loading itself, the asset database may not be ready yet
        EditorApplication.delayCall += ApplyMissing;
    }

    // Only the prefabs that don't have their model yet
    private static void ApplyMissing()
    {
        foreach (KeyValuePair<string, string> pair in Models)
        {
            string prefabPath = PrefabFolder + pair.Key + ".prefab";
            GameObject prefab = AssetDatabase.LoadAssetAtPath<GameObject>(prefabPath);
            Transform pivot = prefab != null ? prefab.transform.Find("HeadPivot") : null;
            if (pivot != null && pivot.Find(HeadName) == null)
            {
                ApplyModel(prefabPath, ModelFolder + pair.Value + ".fbx");
            }
        }
    }

    [MenuItem("Depth Wars/Apply Tower Models")]
    public static void Apply()
    {
        int done = 0;
        foreach (KeyValuePair<string, string> pair in Models)
        {
            if (ApplyModel(PrefabFolder + pair.Key + ".prefab", ModelFolder + pair.Value + ".fbx"))
            {
                done++;
            }
        }
        Debug.Log($"Tower models: {done} of {Models.Count} prefabs updated");
    }

    private static bool ApplyModel(string prefabPath, string modelPath)
    {
        GameObject model = AssetDatabase.LoadAssetAtPath<GameObject>(modelPath);
        if (model == null)
        {
            Debug.LogWarning($"Tower models: no model at {modelPath}");
            return false;
        }

        Transform modelBase = model.transform.Find("Base");
        Transform modelHead = model.transform.Find("Head");
        if (modelBase == null || modelHead == null)
        {
            Debug.LogWarning($"Tower models: {modelPath} needs a Base and a Head object");
            return false;
        }

        GameObject root = PrefabUtility.LoadPrefabContents(prefabPath);
        try
        {
            Transform pivot = root.transform.Find("HeadPivot");
            if (pivot == null)
            {
                Debug.LogWarning($"Tower models: {prefabPath} has no HeadPivot");
                return false;
            }

            // The old blocks (some towers have more than one block in the head), and the model of an earlier run
            DestroyChild(root.transform, "TowerStand");
            DestroyChild(root.transform, BaseName);
            while (pivot.childCount > 0)
            {
                Object.DestroyImmediate(pivot.GetChild(0).gameObject);
            }

            // Copies keep the rotation the FBX import gave them, the position comes from the prefab
            GameObject newBase = Object.Instantiate(modelBase.gameObject, root.transform, false);
            newBase.name = BaseName;
            newBase.transform.localPosition = Vector3.zero;

            GameObject newHead = Object.Instantiate(modelHead.gameObject, pivot, false);
            newHead.name = HeadName;
            newHead.transform.localPosition = Vector3.zero;

            PrefabUtility.SaveAsPrefabAsset(root, prefabPath);
            return true;
        }
        finally
        {
            PrefabUtility.UnloadPrefabContents(root);
        }
    }

    // A model in Assets/Models/Towers was imported again, for example after it was changed in Blender
    private class ModelImportWatcher : AssetPostprocessor
    {
        private static void OnPostprocessAllAssets(string[] imported, string[] deleted, string[] moved, string[] movedFrom)
        {
            foreach (string path in imported)
            {
                if (path.StartsWith(ModelFolder) && path.EndsWith(".fbx"))
                {
                    EditorApplication.delayCall += Apply;
                    return;
                }
            }
        }
    }

    private static void DestroyChild(Transform parent, string name)
    {
        Transform child = parent.Find(name);
        if (child != null)
        {
            Object.DestroyImmediate(child.gameObject);
        }
    }
}
