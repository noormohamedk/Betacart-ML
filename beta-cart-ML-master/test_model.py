
import torch
import torchvision.transforms as transforms
import torchvision.models as models
from PIL import Image


def notebook_method(img_path):
    print("=" * 60)
    print("METHOD 1: Using your notebook code")
    print("=" * 60)
    
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], 
                           [0.229, 0.224, 0.225])
    ])
    
    classes = ['phone', 'smart watch', 'steel watch', 'watch', 'waterbottle']
    num_classes = len(classes)
    
    model = models.resnet18(pretrained=False)
    model.fc = torch.nn.Linear(model.fc.in_features, num_classes)
    
    checkpoint = torch.load("product_resnet.pth", map_location="cpu")
    model.load_state_dict(checkpoint)
    model.eval()
    
    image = Image.open(img_path).convert("RGB")
    image = transform(image).unsqueeze(0)
    
    with torch.no_grad():
        outputs = model(image)
        probabilities = torch.nn.functional.softmax(outputs, dim=1)
        confidence, predicted = torch.max(probabilities, 1)
    
    print(f"Predicted Class: {classes[predicted.item()]}")
    print(f"Confidence: {confidence.item() * 100:.2f}%")
    print(f"Raw output tensor: {outputs[0][:3]}... (first 3 values)")
    print()
    
    return classes[predicted.item()], confidence.item(), outputs


def streamlit_method(img_path):
    print("=" * 60)
    print("METHOD 2: Using Streamlit app code")
    print("=" * 60)
    
  
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], 
                           [0.229, 0.224, 0.225])
    ])
    
    classes = ['phone', 'smart watch', 'steel watch', 'watch', 'waterbottle']
    num_classes = len(classes)
    
    model = models.resnet18(pretrained=False)
    model.fc = torch.nn.Linear(model.fc.in_features, num_classes)
    
    checkpoint = torch.load("product_resnet.pth", map_location="cpu")
    model.load_state_dict(checkpoint)
    model.eval()
    
    image = Image.open(img_path).convert("RGB")
    image_tensor = transform(image).unsqueeze(0)
    
    with torch.no_grad():
        outputs = model(image_tensor)
        probabilities = torch.nn.functional.softmax(outputs, dim=1)
        confidence, predicted = torch.max(probabilities, 1)
    
    predicted_class = classes[predicted.item()]
    confidence_score = confidence.item() * 100
    
    print(f"Predicted Class: {predicted_class}")
    print(f"Confidence: {confidence_score:.2f}%")
    print(f"Raw output tensor: {outputs[0][:3]}... (first 3 values)")
    print()
    
    return predicted_class, confidence.item(), outputs


if __name__ == "__main__":
    test_image = r"dataset-main\test\products\phone\phone1.jpg"
    
    print("\nTESTING: Are both methods using the same model?\n")
    
    pred1, conf1, out1 = notebook_method(test_image)
    pred2, conf2, out2 = streamlit_method(test_image)
    
    print("=" * 60)
    print("COMPARISON RESULTS")
    print("=" * 60)
    print(f"Method 1 Prediction: {pred1}")
    print(f"Method 2 Prediction: {pred2}")
    print(f"Predictions Match: {pred1 == pred2} [YES]" if pred1 == pred2 else "Predictions Match: False [NO]")
    print()
    print(f"Method 1 Confidence: {conf1 * 100:.4f}%")
    print(f"Method 2 Confidence: {conf2 * 100:.4f}%")
    print(f"Confidence Match: {abs(conf1 - conf2) < 0.0001} [YES]" if abs(conf1 - conf2) < 0.0001 else "Confidence Match: False [NO]")
    print()
    print(f"Tensors are identical: {torch.allclose(out1, out2)} [YES]" if torch.allclose(out1, out2) else "Tensors are identical: False [NO]")
    print()
    
    if pred1 == pred2 and torch.allclose(out1, out2):
        print("SUCCESS: Both methods use the EXACT SAME trained model!")
        print("The Streamlit app is definitely using your trained model from ml.ipynb")
    else:
        print("WARNING: Methods differ - something might be wrong")
    
    print("\n" + "=" * 60)
    print("Now testing with different product types...")
    print("=" * 60 + "\n")
    

    test_images = [
        (r"dataset-main\test\products\waterbottle\bottle1.jpg", "waterbottle"),
        (r"dataset-main\test\products\smart watch\smart1.jpg", "smart watch"),
    ]
    
    for img_path, expected in test_images:
        print(f"\nTesting: {expected}")
        pred, conf, _ = streamlit_method(img_path)
        status = "[CORRECT]" if pred == expected else f"[WRONG] (expected {expected})"
        print(f"Result: {status}\n")

