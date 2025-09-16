#-----------------------------------------------------------------------------
# Nombre de la Clase: 	HTMLObject
# Ubicación:			Std
# Descripción: 			Genera un objeto HTML
# Version:				1.00
# Fecha de Release:		06 de Agosto de 2007
# Autor:				Diego Arcusin
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
#	new: 		Descripción Método Constructor
#				Retorna:	Referencia al Objeto.
#
#-----------------------------------------------------------------------------
# Tipos posibles:	
#			InputText - Formulario de Input
#-----------------------------------------------------------------------------
package Std::HTMLObject;

use strict;

use Std::Config;

sub new {
	my $class			= shift;
	
	my $object = {};

	bless $object, $class;

	$object->setproperty('tipo', 		'text');
	$object->setproperty('name', 		'');
	$object->setproperty('value',	 	'');
	$object->setproperty('clasecss', 	'');
	$object->setproperty('validacion', 	'');
	$object->setproperty('nulos', 		'S');
	$object->setproperty('atributos',	'');
	$object->setproperty('helper',		'');
	
	return $object;
}


sub getproperty{
	my $object= shift;
	my $property= shift;
	
	return $object->{$property};
}

sub setproperty{
	my $object= shift;
	my $property= shift;
	my $valor= shift;

	$object->{$property}=$valor;
	
	return $object->{$property};
}


sub getEstilo{
	my $object= shift;
		
	my $retorno=$object->getproperty('clasecss');
	
	if (!($retorno))
		{
			if (($object->getproperty('tipo') eq "text") || ($object->getproperty('tipo') eq "password") || ($object->getproperty('tipo') eq "textarea"))
				{$retorno=$Std::Theme::EstiloInputform;}
			elsif ($object->getproperty('tipo') eq "link")
				{$retorno=$Std::Theme::EstiloEnlace;}
			elsif ($object->getproperty('tipo') eq "celda")
				{$retorno=$Std::Theme::EstiloCeldaTexto;}
			elsif (($object->getproperty('tipo') eq "button") || ($object->getproperty('tipo') eq "submit"))
				{$retorno=$Std::Theme::EstiloBoton;}
			elsif ($object->getproperty('tipo') eq "radio")
				{$retorno=$Std::Theme::EstiloOption;}
		}
			
	return $retorno;
}

sub gethtml{
	my $object       = shift;

	my $txt_html = "";

	
	#========================================================
	#== TRATO ETIQUETA DE APERTURA
	#========================================================
	if ($object->getproperty('tipo') eq "link")
		{
			#== Trato Enlaces
			$txt_html.= "<a href=\"" . $object->getproperty('href') . "\"  name=\"" . $object->getproperty('name') . "\" id=\"" . $object->getproperty('name') . "\" ";
		}
	elsif ($object->getproperty('tipo') eq "celda")
		{
			#== Trato Celdas
			$txt_html.= "<td name=\"" . $object->getproperty('name') . "\" id=\"" . $object->getproperty('name') . "\" ";
		}
	elsif ($object->getproperty('tipo') eq "img")
		{
			#== Trato Imagenes
			$txt_html.= "<img  src=\"" . $object->getproperty('src') . "\"   title=\"" . $object->getproperty('alt') . "\" name=\"" . $object->getproperty('name') . "\" id=\"" . $object->getproperty('name') . "\" ";
		}
	elsif ($object->getproperty('tipo') eq "pdf")
		{
			#== Trato Imagenes
			$txt_html.= "<embed  src=\"" . $object->getproperty('src') . "\"  type=\"application/pdf\" alt=\"" . $object->getproperty('alt') . "\" width=\"100%\" height=\"100%\" ";
		}
		
	elsif (($object->getproperty('tipo') eq "textarea") || ($object->getproperty('tipo') eq "textareahtml"))
		{
			#== Trato TextArea
			$txt_html.= "<textarea name=\"" . $object->getproperty('name') . "\"  id=\"" . $object->getproperty('name') . "\"";
		}
	else
		{
			#== Trato Objetos de Formulario
			$txt_html.= "<input name=\"" . $object->getproperty('name') . "\"  id=\"" . $object->getproperty('name') . "\" type=\"" . $object->getproperty('tipo') . "\" value=\"" . $object->getproperty('value') . "\"";

			#== Agrego Validaciones para OnBlur ==============================================
			if ($object->getproperty('validacion'))
				{
					if ($object->getproperty('validacion') eq "fecha")
						{
						 #== Validaciones Para campos de Fecha
						 $txt_html.= ' onKeyUp=" this.value = this.value.replace(/[^\/\d-]/g, \'\');"';  
						}
					elsif ($object->getproperty('validacion') eq "hora")
						{
						 #== Validaciones Para campos de Hora
						 $txt_html.= ' onKeyUp=" this.value = this.value.replace(/[^/\d:]/g, \'\');"';  
						}
					elsif ($object->getproperty('validacion') eq "uppercase")
						{
						 #== Validaciones Para campos de Hora
						 $txt_html.= ' onKeyUp=" this.value = this.value.toUpperCase();"';  
						}
					elsif (($object->getproperty('validacion') eq "naturalcero") || ($object->getproperty('validacion') eq "natural"))
						{
						 #== Validaciones Para campos Numéricos
						 $txt_html.= " onblur=\"valido_campo('numero', '" . $object->getproperty('name') . "','naturalcero','S');\"";
						 $txt_html.= ' onKeyUp=" this.value = this.value.replace(/[^/\d]/g, \'\');"';  
						}
					elsif (($object->getproperty('validacion') eq "tipo_comprobante") )
						{
						 #== Validaciones Para campos tipo_comprobante
						 $txt_html.= ' onKeyUp=" this.value = this.value.toUpperCase();"'; 
						 $txt_html.= " valido_campo('ncomp', '" . $object->getproperty('name') .
												"','tipo_comprobante','" . $object->getproperty('nulos') ."')";
						 
						}	
					elsif ($object->getproperty('validacion') eq "decimal")
						{
						 #== Validaciones Para campos Decimales
						 $txt_html.= " onblur=\"valido_campo('numero', '" . $object->getproperty('name') . "','decimal','S');\"";
						 $txt_html.= ' onKeyUp=" this.value = this.value.replace(/[^/\d' . $Std::Config::decimal_char . ']/g, \'\');"';  
						}
					elsif ($object->getproperty('validacion') eq "decimal_negpos")
						{
						 #== Validaciones Para campos Decimales
						 $txt_html.= " onblur=\"valido_campo('numero', '" . $object->getproperty('name') . "','decimal_negpos','S');\"";
						 $txt_html.= ' onKeyUp=" this.value = this.value.replace(/[^-/\d' . $Std::Config::decimal_char . ']/g, \'\');"';  
						}	
				}
		}		

	#== Agrego la Clase
	if ($object->getEstilo())
		{$txt_html.= " class=\"" . $object->getEstilo() . "\" ";}

	#== Agrego Atributos opcionales
	if ($object->getproperty('atributos'))
		{
		 my $atributos=$object->getproperty('atributos');
		 foreach my $key (keys %$atributos)
		  	{$txt_html.= " " . $key . "=\"" . $atributos->{$key} . "\"";}
		}

	#== Agrego Checked
	if ($object->getproperty('checked'))
		{$txt_html.= " checked";}

	$txt_html.= ">";

	#========================================================
	#== TRATO CONTENIDO
	#========================================================
	$txt_html.= $object->getproperty('content');

	#========================================================
	#== TRATO ETIQUETA DE CIERRE
	#========================================================
	if ($object->getproperty('tipo') eq "link")
		{
			#== Trato Enlaces
			$txt_html.= "</a>\n";
		}
	elsif ($object->getproperty('tipo') eq "celda")
		{
			#== Trato Enlaces
			$txt_html.= "</td>\n";
		}
	elsif ($object->getproperty('tipo') eq "textarea")
		{
			#== Trato Cierre Textarea
			$txt_html.= "</textarea>\n";
		}
	elsif ($object->getproperty('tipo') eq "textareahtml")
		{
			#== Trato Cierre Textarea
			$txt_html.= "</textarea>\n";
			$txt_html.="<script language=javascript1.2>editor_generate('" . $object->getproperty('name') . "')</script>\n";				  	  	  
		}

	#========================================================
	#== TRATO HELPS
	#========================================================
	if ($object->getproperty('helper') eq "calendario")
		{
			$txt_html.= " <img src=\"" . $Std::Theme::iconocalendario . "\" id=\"trigger_" . $object->getproperty('name') . "\"\n";
			$txt_html.= "     style=\"cursor: pointer; border: 1px solid red;\"\n";
			$txt_html.= "     title=\"Date selector\"\n";
			$txt_html.= "     onmouseover=\"this.style.background='red';\"\n";
			$txt_html.= "     onmouseout=\"this.style.background=''\" />\n";
			$txt_html.= "<script type=\"text/javascript\">\n";
			$txt_html.= "    Calendar.setup({\n";
			$txt_html.= "        inputField     :    \"" . $object->getproperty('name') . "\",\n";
			$txt_html.= "        button         :    \"trigger_" . $object->getproperty('name') . "\",\n";
			$txt_html.= "        singleClick    :    true\n";
			$txt_html.= "    });\n";
			$txt_html.= "</script>\n";
		}

	return $txt_html;
}

sub IncluyoValidaciones{
	my $object       = shift;
	my $validaciones = shift;
	my $tipo		 = shift;

	my $txt_html = "";

	#== Inlcuyo Validaciones ==============================================
	if ($tipo eq "AJAX")
		{
			$txt_html = 'if (!(' . $validaciones . ' true)) {return false};';
		}
	else
		{
			$txt_html = ' onSubmit="return (' . $validaciones . ' true);"';
		}

	return $txt_html;
}

sub getvalidacionsubmit{
	my $object       = shift;

	my $txt_html = "";

	
	#== Agrego Validaciones ==============================================
	if ($object->getproperty('validacion'))
		{
			if ($object->getproperty('validacion') eq "fecha")
				{
				 #== Validaciones Para campos de Fecha
				 $txt_html.= " valido_campo('fecha', '" . $object->getproperty('name') . "','" . $Std::Config::date_fmt . "','" . $object->getproperty('nulos') ."')";
				}
			elsif ($object->getproperty('validacion') eq "hora")
				{
				 #== Validaciones Para campos de hora
				 $txt_html.= " valido_campo('hora', '" . $object->getproperty('name') . "','hora','" . $object->getproperty('nulos') ."')";
				}
			elsif ($object->getproperty('validacion') eq "naturalcero")
				{
				 #== Validaciones Para campos de Numero
				 $txt_html.= " valido_campo('numero', '" . $object->getproperty('name') . "','naturalcero','" . $object->getproperty('nulos') ."')";
				}
			elsif ($object->getproperty('validacion') eq "tipo_comprobante")
				{
				 #== Validaciones Para campos de tipo_comprobante
				 $txt_html.= " valido_campo('ncomp', '" . $object->getproperty('name') . "','tipo_comprobante','" . $object->getproperty('nulos') ."')";
				}
			elsif ($object->getproperty('validacion') eq "operacion")
				{
				 #== Validaciones Para campos de tipo operacion
				 $txt_html.= " valido_campo('nro_ext_operacion', '" . $object->getproperty('name') . "','operacion','" . $object->getproperty('nulos') ."')";
				}	
			else
				{
				 #== Validaciones Para campos de generico
				 $txt_html.= " valido_campo('generico', '" . $object->getproperty('name') . "','','" . $object->getproperty('nulos') ."')";
				}
			
			$txt_html.= " &&";
		}		

	return $txt_html;
}

1;
