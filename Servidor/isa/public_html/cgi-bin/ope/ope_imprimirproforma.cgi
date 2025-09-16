#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Tango::OC;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::Cliente;
use Ope::Buque;
use Ope::Operacion;
use Ope::Calculos;
use Std::HTMLObject;
use Spreadsheet::WriteExcel;
use Excel::Writer::XLSX;
use MIME::QuotedPrint;
use MIME::Base64;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="imprimirproforma";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $action				= $param->getparam("action");

my $forminput	= Std::Forms->new();

if ( !($action) && $forminput->getfield('cb_cliente'))
{
	$action = "imprimir_prof_cliente";
}elsif ( !($action) && $forminput->getfield('cb_costos'))
{
	$action = "presentar";
} elsif(!($action) && !$forminput->getfield('cb_cliente') && !$forminput->getfield('cb_costos'))
	{$action = "elegir";}

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";
	
	if ($action eq "elegir")
	{

		my $tempform = Std::Template->new();
		$tempform->setruta($Ope::Config::formelegirimpresion);
		$tempform->setheaderhtml(0);
			
		my $camposform;
		my $validaciones="";

		$camposform->{'txt_errores'}	= $txt_errores;
		$camposform->{'action_form'}	= $Ope::Config::cgiimprimirproforma . "?id=" . $id_operacion_input;
		
		# Tipo de proforma
		my $v_combo_tipoprof		= &armoComboTipoProforma('cb_tipo',$forminput->getfield('cb_tipo'));	
		$camposform->{'cb_tipo'} 	= $v_combo_tipoprof->gethtml();
		
		# Bancos
		
		my $operacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
	
		
		my $id_sucursal = $operacion->getProperty('id_sucursal');
		
		my $where;
		
		if ($id_sucursal eq 1){
			$where = " AND id_banco=7 ";
		}
		
		my $v_combo_tipobancos		= 	Std::ComboTabla->new($conexionbd->conexion(),'cb_bancos',
													'isa_sucursales_bancos WHERE id_sucursal= '.$id_sucursal.'  '.$where.' ', 'id_banco', 'banco',
													$forminput->getfield('cb_bancos'), '','');
													
													
		$camposform->{'cb_bancos'} 	= $v_combo_tipobancos->gethtml('Y');

		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','submit');
		$campoaux->setproperty('name','boton');
		$campoaux->setproperty('value','Imprimir');
		$camposform->{'boton'} = $campoaux->gethtml();
				
		$tempform->setcampos($camposform);
		$pantalla = $tempform->parsear();
	}
	elsif ($action eq "presentar")
	{

			if ( $id_operacion_input )
			{
				my $operacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);


				my $tempform = Std::Template->new();
				$tempform->setruta($Ope::Config::formpresentarproforma);
				$tempform->setheaderhtml(0);
			
				my $camposform;
				my $validaciones="";

				$camposform->{'txt_errores'}	= $txt_errores;
						
				$camposform->{'nro_ext_operacion'}	= $operacion->getProperty('nro_ext_operacion');

				my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$operacion->getProperty('id_buque'));
				my $obj_sucursal= Ope::Sucursal->new($conexionbd->conexion(),$operacion->getProperty('id_sucursal'));

				$camposform->{'id_sucursal'}	= $obj_sucursal->getProperty('nombre_sucursal');
				my $nro_proforma = $obj_sucursal->getProperty('nro_proforma') + 1;
				
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','text');
				$campoaux->setproperty('name','nro_proforma');
				$campoaux->setproperty('value', $nro_proforma);
				my $atributos=undef;
				$atributos->{'size'}='6';
				$atributos->{'maxlength'}='6';
				$campoaux->setproperty('atributos',$atributos);
				$campoaux->setproperty('validacion','decimal');
				$campoaux->setproperty('nulos','N');
				$validaciones.= $campoaux->getvalidacionsubmit();
				$camposform->{'nro_proforma'} = $campoaux->gethtml();
				
				#==== Campo id_banco
				my $v_combo_bancos		= &ArmoComboBancos($operacion->getProperty('id_sucursal'));
				$camposform->{'id_banco'}  =  $v_combo_bancos->gethtml('N', '', 'value', 'asc');
				
				$camposform->{'buque'}	= $obj_buque->getProperty('nombre');
				
				$camposform->{'tabla'} 	= $operacion->GetTablaProforma();
						
				my $sentencia = $Ope::Config::cgiimpresion . "?id=" . $operacion->getProperty('id_operacion') . 
											"&operacion=" . $operacion->getProperty('nro_ext_operacion');
				$camposform->{'action_form'}	= $Ope::Config::cgiimpresion . "?id=" . $operacion->getProperty('id_operacion') 
												. "&operacion=" . $operacion->getProperty('nro_ext_operacion');

				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','submit');
				$campoaux->setproperty('name','boton');
				$campoaux->setproperty('value','Imprimir');
				
				$camposform->{'agregaritem'}  = $campoaux->gethtml();
			
					
			
				$tempform->setcampos($camposform);
				$pantalla = $tempform->parsear();
			} else {
			
				$pantalla = " Acción inválida! ";
			
			}
			
				
		}
	elsif ($action eq "imprimir_prof_cliente")
	{

			if ( $id_operacion_input )
			{
				my $operacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
				

				(my $arregloitems, my $cantitems )= $operacion->GetAllItemsProformaCliente();
				
				my $resultado =	$operacion->listoProformaClienteExcel($arregloitems, $cantitems, $forminput->getfield('cb_tipo'),
														$forminput->getfield('cb_bancos'), $forminput->getfield('cb_encabezado'));	
				$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";
							
			} else {
			
				$pantalla = " Acción inválida! ";
			
			}	
		}	
	else
		{$pantalla = "Para continuar seleccione una Operación haciendo <a href=\"" . $Ope::Config::cgilisoperaciones . "\">Click Aquí</a>.";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Proforma');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}


sub armoComboTipoProforma{
	my $f_tipoprof     		= shift;
	my $tipo_selected		= shift;
		
	if (!$tipo_selected)
		{$tipo_selected = '0';}
		
	my $combotipoprof	= Std::ComboOpciones->new($f_tipoprof,$tipo_selected);
	$combotipoprof->addopcion('0'   ,'DESCUENTOS');
	$combotipoprof->addopcion('1'   ,'NETA');
	
	return $combotipoprof;
}

sub ArmoComboBancos {

	my $id_sucursal = shift;
	#====================================================================================
	# Traigo Bancos asociados a la sucursal
	#====================================================================================
	my $queryst ="";
	$queryst.=" SELECT ";
	$queryst.="      id_banco, banco, moneda, nro_cuenta ";
	$queryst.=" FROM isa_sucursales_bancos ";
	$queryst.="  WHERE id_sucursal = " . $id_sucursal ;
	$queryst.=" ORDER BY banco, moneda ASC ";
	

	$Std::Config::debugging_digikol->ShowOnDebug('Sentencia armo combo bancos :  -> ' . $queryst . "<br> ");

	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();


	my $combotipo= Std::ComboOpciones->new('id_banco', '', '', '');

	##$combotipo->addopcion('','');
    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)

	 {
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_banco'}, 
						$arreglooperacion->[$x_operacion]{'banco'} . " - " .
					    $arreglooperacion->[$x_operacion]{'moneda'}. " - " .
						$arreglooperacion->[$x_operacion]{'nro_cuenta'});
																			
	 }

	return $combotipo;
}
sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;

	my $txt_errores="";
	
	if ($nextaction eq "proformar")
		{
		 $nextaction = 'proformar';
		 return $action, $txt_errores;
		}

   return $nextaction, $txt_errores;
}

1;